"""Pomodorino — Streamlit Demo UI

Run:  streamlit run streamlit_demo.py
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import streamlit as st

st.set_page_config(
    page_title="Pomodorino",
    page_icon="🍅",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────
st.markdown("""
<style>
    .block-container { padding-top: 2rem; }
    div[data-testid="stMetricValue"] { font-size: 1.8rem; }
    /* Bigger sidebar nav items */
    div[data-testid="stSidebar"] div[role="radiogroup"] label {
        font-size: 1.25rem !important;
        padding: 0.6rem 0.4rem !important;
    }
    div[data-testid="stSidebar"] div[role="radiogroup"] label p {
        font-size: 1.25rem !important;
    }
</style>
""", unsafe_allow_html=True)

if "api_url" not in st.session_state:
    st.session_state["api_url"] = "http://localhost:8000"
API = st.session_state["api_url"]


def api_get(path: str):
    try:
        r = requests.get(f"{API}{path}", timeout=120)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"GET {path} failed: {e}")
        return None


def api_post(path: str, body: dict):
    try:
        r = requests.post(f"{API}{path}", json=body, timeout=120)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"POST {path} failed: {e}")
        return None


def _api_post_threadsafe(path: str, body: dict):
    """POST without writing to Streamlit (safe for use in threads)."""
    try:
        r = requests.post(f"{API}{path}", json=body, timeout=180)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"_error": str(e)}


def mastery_bar(mastery, width=120):
    """Render a colored mastery progress bar as HTML."""
    if mastery is None:
        return '<span style="color:#999; font-size:0.85em;">not started</span>'
    pct = int(mastery * 100)
    if pct >= 80:
        color = "#16a34a"
    elif pct >= 50:
        color = "#ca8a04"
    else:
        color = "#dc2626"
    return (
        f'<div style="display:inline-flex;align-items:center;gap:8px;">'
        f'<div style="width:{width}px;height:8px;background:#e5e7eb;border-radius:4px;overflow:hidden;">'
        f'<div style="width:{pct}%;height:100%;background:{color};border-radius:4px;"></div>'
        f'</div>'
        f'<span style="font-size:0.85em;color:{color};font-weight:600;">{pct}%</span>'
        f'</div>'
    )


# ── Parallel generation helpers ──────────────────────────────────

def generate_all_lessons(concepts: list[dict], progress_container) -> dict[str, dict]:
    """Generate lessons for all concepts in parallel. Returns {concept_id: lesson}."""
    results = {}
    total = len(concepts)
    progress_bar = progress_container.progress(0, text=f"Generating lessons: 0/{total}")

    with ThreadPoolExecutor(max_workers=5) as executor:
        future_to_concept = {
            executor.submit(_api_post_threadsafe, "/api/lessons/generate", {"concept_id": c["id"]}): c
            for c in concepts
        }
        done_count = 0
        for future in as_completed(future_to_concept):
            concept = future_to_concept[future]
            cid = concept["id"]
            done_count += 1
            try:
                lesson = future.result()
                if lesson and "_error" not in lesson:
                    results[cid] = lesson
            except Exception:
                pass
            progress_bar.progress(
                done_count / total,
                text=f"Generating lessons: {done_count}/{total} — latest: {concept.get('name', cid)}"
            )

    progress_bar.progress(1.0, text=f"Lessons complete: {len(results)}/{total} succeeded")
    return results


def generate_quizzes_and_audio(
    lessons: dict[str, dict],
    include_audio: bool,
    progress_container,
) -> tuple[dict[str, dict], dict[str, dict]]:
    """Generate quizzes (and optionally audio) in parallel for all lessons.

    Both quiz and audio depend on lesson content_md, so they run
    concurrently per concept after lessons are ready.
    """
    quiz_results = {}
    audio_results = {}

    tasks = []
    for cid, lesson in lessons.items():
        content_md = lesson.get("content_md", "")
        if not content_md:
            continue
        tasks.append(("quiz", cid, content_md))
        if include_audio:
            tasks.append(("audio", cid, content_md))

    if not tasks:
        return quiz_results, audio_results

    total = len(tasks)
    progress_bar = progress_container.progress(
        0, text=f"Generating quizzes{' + audio' if include_audio else ''}: 0/{total}"
    )

    with ThreadPoolExecutor(max_workers=6) as executor:
        future_to_task = {}
        for task_type, cid, content_md in tasks:
            if task_type == "quiz":
                body = {"concept_id": cid, "content_md": content_md}
                fut = executor.submit(_api_post_threadsafe, "/api/quizzes/generate", body)
            else:
                body = {"concept_id": cid, "content_md": content_md}
                fut = executor.submit(_api_post_threadsafe, "/api/audio/generate", body)
            future_to_task[fut] = (task_type, cid)

        done_count = 0
        for future in as_completed(future_to_task):
            task_type, cid = future_to_task[future]
            done_count += 1
            try:
                result = future.result()
                if result and "_error" not in result:
                    if task_type == "quiz":
                        quiz_results[cid] = result
                    else:
                        audio_results[cid] = result
            except Exception:
                pass
            progress_bar.progress(
                done_count / total,
                text=f"{'Quiz' if task_type == 'quiz' else 'Audio'} for {cid}: {done_count}/{total}"
            )

    progress_bar.progress(1.0, text=f"Done: {len(quiz_results)} quizzes, {len(audio_results)} audio files")
    return quiz_results, audio_results


# ── Sidebar ───────────────────────────────────────────────────────
st.sidebar.markdown("# 🍅 Pomodorino")
st.sidebar.caption("Your knowledge has a shape.")

page = st.sidebar.radio(
    "Navigate",
    ["🏠 Dashboard", "🔍 Discover", "📖 Learn", "🎧 Audio"],
    label_visibility="collapsed",
)

st.sidebar.markdown("---")

# Less relevant info at the bottom
health = api_get("/api/health")
if health and health.get("status") == "ok":
    st.sidebar.success("Backend connected", icon="✅")
else:
    st.sidebar.error("Backend unreachable", icon="❌")
    st.stop()

with st.sidebar.expander("Settings"):
    st.session_state["api_url"] = st.text_input("Backend URL", value=API)

# ══════════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════════
if page == "🏠 Dashboard":
    st.title("🍅 Pomodorino")
    st.caption("Knowledge graph learning platform — your knowledge has a shape.")

    data = api_get("/api/graph/full")
    if not data or not data.get("nodes"):
        st.markdown("---")
        st.markdown(
            "### Welcome! Your knowledge graph is empty.\n\n"
            "Go to **🔍 Discover** to add your first topic."
        )
        st.stop()

    stats = data.get("stats", {})
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])

    # Metrics row
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Concepts", stats.get("total_concepts", 0))
    col2.metric("Domains", stats.get("total_domains", 0))
    col3.metric("Bridges", stats.get("total_bridges", 0))
    col4.metric("Frontier", stats.get("frontier_count", 0))
    col5.metric("Mastered", stats.get("mastered_count", 0))

    st.markdown("---")

    # Group by domain
    domains: dict[str, list] = {}
    for n in nodes:
        d = n.get("domain", "Unknown")
        domains.setdefault(d, []).append(n)

    for domain, concepts in sorted(domains.items()):
        color = concepts[0].get("domain_color", "#888")
        mastered = sum(1 for c in concepts if c.get("mastery") is not None and c["mastery"] >= 0.8)
        frontier = sum(1 for c in concepts if c.get("is_frontier"))

        with st.expander(f"**{domain}** — {len(concepts)} concepts, {mastered} mastered, {frontier} frontier", expanded=True):
            for c in sorted(concepts, key=lambda x: (x.get("mastery") is None, -(x.get("mastery") or 0))):
                cols = st.columns([3, 2, 1])
                name = c["name"]
                if c.get("is_frontier"):
                    name += " ⭐"
                if c.get("is_bridge"):
                    name += " 🌉"
                cols[0].markdown(f"**{name}**")
                cols[1].markdown(mastery_bar(c.get("mastery")), unsafe_allow_html=True)
                cols[2].caption(f"diff: {c.get('difficulty', '?')}/10")

    # Connections
    if edges:
        with st.expander(f"Connections ({len(edges)} edges)"):
            for e in edges:
                st.text(f"  {e['source']}  →  {e['target']}  ({e['type']})")


# ══════════════════════════════════════════════════════════════════
# DISCOVER
# ══════════════════════════════════════════════════════════════════
elif page == "🔍 Discover":
    st.title("🔍 Discover a Topic")
    st.caption("The Discovery Agent will explore a topic and build a concept map in your knowledge graph.")

    col_form, col_domains = st.columns([2, 1])

    with col_form:
        with st.form("discovery_form"):
            interest = st.text_input(
                "What do you want to learn?",
                placeholder="e.g. quantum computing, jazz harmony, stoic philosophy",
            )
            col_a, col_b = st.columns(2)
            priority = col_a.slider("Priority", 1, 10, 5)
            session_min = col_b.slider("Session (min)", 5, 60, 15)
            submitted = st.form_submit_button("🔍 Discover", type="primary", use_container_width=True)

        if submitted and interest:
            with st.spinner(f"Discovering '{interest}'... (this calls Bedrock Claude, may take 30-60s)"):
                start = time.time()
                result = api_post("/api/interests", {
                    "interest": interest,
                    "priority": priority,
                    "session_minutes": session_min,
                })
                elapsed = time.time() - start

            if result:
                st.success(f"Done in {elapsed:.1f}s")

                m1, m2 = st.columns(2)
                m1.metric("Concepts Found", result.get("concepts_found", 0))
                m2.metric("Connections", result.get("connections", 0))

                if result.get("message"):
                    st.info(result["message"])

                concepts = result.get("concepts", [])
                if concepts:
                    st.markdown("**Discovered Concepts:**")
                    for c in concepts:
                        st.markdown(f"- **{c.get('name', '?')}** — {c.get('description', '')[:80]}")

                # Store discovered concepts for batch generation
                st.session_state["discovered_concepts"] = concepts

        # ── Batch generation buttons (shown after discovery) ─────
        discovered = st.session_state.get("discovered_concepts", [])
        if discovered:
            st.markdown("---")
            st.markdown("### 🚀 Batch Generate Content")
            st.caption(
                f"{len(discovered)} concepts discovered. "
                "Generate lessons, quizzes, and audio for all of them in parallel."
            )

            btn_col1, btn_col2, btn_col3 = st.columns(3)

            with btn_col1:
                gen_lessons = st.button(
                    "📝 Generate All Lessons",
                    type="primary",
                    use_container_width=True,
                    key="batch_lessons",
                )
            with btn_col2:
                gen_lessons_quizzes = st.button(
                    "📝+🧠 Lessons + Quizzes",
                    use_container_width=True,
                    key="batch_lessons_quizzes",
                )
            with btn_col3:
                gen_all = st.button(
                    "📝+🧠+🎧 All + Audio",
                    use_container_width=True,
                    key="batch_all",
                )

            if gen_lessons or gen_lessons_quizzes or gen_all:
                total_steps = "3" if gen_all else ("2" if gen_lessons_quizzes else "1")
                start = time.time()
                progress_area = st.container()

                # Step 1: Generate all lessons in parallel
                progress_area.markdown(f"**Step 1/{total_steps}:** Generating lessons in parallel...")
                lessons = generate_all_lessons(discovered, progress_area)
                st.session_state["batch_lessons"] = lessons

                if lessons:
                    with st.expander(f"📝 {len(lessons)} Lessons Generated", expanded=False):
                        for cid, lesson in lessons.items():
                            st.markdown(
                                f"**{lesson.get('concept_name', cid)}** — "
                                f"{lesson.get('format', '?')} ({lesson.get('duration_minutes', '?')} min)"
                            )

                # Step 2: Generate quizzes (+ audio) in parallel
                # Both depend on lesson content_md, so they run after lessons
                # but quiz and audio for the same concept run concurrently
                if (gen_lessons_quizzes or gen_all) and lessons:
                    include_audio = gen_all
                    step_label = "quizzes + audio" if include_audio else "quizzes"
                    progress_area.markdown(
                        f"**Step 2/{total_steps}:** Generating {step_label} in parallel..."
                    )
                    quizzes, audios = generate_quizzes_and_audio(
                        lessons, include_audio, progress_area
                    )
                    st.session_state["batch_quizzes"] = quizzes
                    st.session_state["batch_audios"] = audios

                    if quizzes:
                        with st.expander(f"🧠 {len(quizzes)} Quizzes Generated", expanded=False):
                            for cid, quiz in quizzes.items():
                                n_q = len(quiz.get("questions", []))
                                st.markdown(f"**{quiz.get('concept_name', cid)}** — {n_q} questions")

                    if audios:
                        with st.expander(f"🎧 {len(audios)} Audio Lessons Generated", expanded=False):
                            for cid, audio in audios.items():
                                st.markdown(
                                    f"**{audio.get('concept_name', cid)}** — "
                                    f"{audio.get('duration_seconds', '?')}s"
                                )
                                audio_url = audio.get("audio_url", "")
                                if audio_url:
                                    full_url = f"{API}{audio_url}" if audio_url.startswith("/") else audio_url
                                    st.audio(full_url)

                elapsed = time.time() - start
                st.success(f"🎉 Batch generation complete in {elapsed:.1f}s")

    with col_domains:
        st.markdown("#### Your Domains")
        domains = api_get("/api/interests")
        if domains:
            for d in domains:
                st.markdown(
                    f'<div style="background:#f8f9fa; border-radius:8px; padding:10px 14px; margin:6px 0; '
                    f'border-left: 4px solid {d.get("color", "#888")};">'
                    f'<strong>{d["name"]}</strong><br>'
                    f'<span style="color:#666; font-size:0.85em;">{d.get("concept_count", 0)} concepts</span>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No domains yet.")


# ══════════════════════════════════════════════════════════════════
# LEARN
# ══════════════════════════════════════════════════════════════════
elif page == "📖 Learn":
    st.title("📖 Learn a Concept")

    graph = api_get("/api/graph/full")
    if not graph or not graph.get("nodes"):
        st.info("No concepts yet. Go to **🔍 Discover** to add a topic first.")
        st.stop()

    nodes = graph["nodes"]
    # Sort: frontier first, then by domain
    nodes_sorted = sorted(nodes, key=lambda n: (not n.get("is_frontier"), n.get("domain", ""), n.get("name", "")))
    concept_map = {n["id"]: n for n in nodes_sorted}
    selected_id = st.selectbox(
        "Pick a concept",
        options=[n["id"] for n in nodes_sorted],
        format_func=lambda x: f"{'⭐ ' if concept_map[x].get('is_frontier') else ''}{concept_map[x]['name']} ({concept_map[x]['domain']})",
    )

    # Concept detail
    detail = api_get(f"/api/concepts/{selected_id}")
    if detail:
        col1, col2, col3 = st.columns(3)
        mastery = detail.get("mastery")
        col1.metric("Mastery", f"{mastery:.0%}" if mastery is not None else "New")
        col2.metric("Difficulty", f"{detail.get('difficulty', '?')}/10")
        col3.metric("Times Seen", detail.get("times_seen", 0))
        if detail.get("description"):
            st.caption(detail["description"])

    st.markdown("---")
    tab_lesson, tab_quiz = st.tabs(["📝 Lesson", "🧠 Quiz"])

    with tab_lesson:
        if st.button("Generate Lesson", type="primary", key="gen_lesson"):
            with st.spinner("Generation Agent is writing your lesson..."):
                start = time.time()
                lesson = api_post("/api/lessons/generate", {"concept_id": selected_id})
                elapsed = time.time() - start

            if lesson:
                st.success(f"Ready in {elapsed:.1f}s — Format: {lesson.get('format', '?')}")
                st.session_state["last_lesson"] = lesson
                if lesson.get("key_concepts"):
                    st.caption("Key concepts: " + ", ".join(lesson["key_concepts"]))
                st.markdown(lesson.get("content_md", "*No content*"))

        elif "last_lesson" in st.session_state and st.session_state["last_lesson"].get("concept_id") == selected_id:
            lesson = st.session_state["last_lesson"]
            st.caption(f"Cached — Format: {lesson.get('format', '?')}")
            if lesson.get("key_concepts"):
                st.caption("Key concepts: " + ", ".join(lesson["key_concepts"]))
            st.markdown(lesson.get("content_md", "*No content*"))

    with tab_quiz:
        lesson_content = st.session_state.get("last_lesson", {}).get("content_md", "")

        if not lesson_content or st.session_state.get("last_lesson", {}).get("concept_id") != selected_id:
            st.info("Generate a lesson first, then come back to take the quiz.")
        else:
            if st.button("Generate Quiz", type="primary", key="gen_quiz"):
                with st.spinner("Quiz Agent is creating questions..."):
                    start = time.time()
                    quiz = api_post("/api/quizzes/generate", {
                        "concept_id": selected_id,
                        "content_md": lesson_content,
                    })
                    elapsed = time.time() - start

                if quiz:
                    st.success(f"Quiz ready in {elapsed:.1f}s — {len(quiz.get('questions', []))} questions")
                    st.session_state["current_quiz"] = quiz

            quiz = st.session_state.get("current_quiz")
            if quiz and quiz.get("questions") and quiz.get("concept_id") == selected_id:
                with st.form("quiz_form"):
                    answers = []
                    for i, q in enumerate(quiz["questions"]):
                        st.markdown(f"**Q{i+1}.** {q['question']}")
                        choice = st.radio(
                            f"Q{i+1}",
                            options=["A", "B", "C", "D"],
                            format_func=lambda x, opts=q["options"]: f"{x}. {opts[ord(x)-65]}",
                            key=f"q_{i}",
                            horizontal=True,
                            label_visibility="collapsed",
                        )
                        answers.append(choice)
                        st.markdown("")  # spacer
                    quiz_submitted = st.form_submit_button("Submit Answers", type="primary", use_container_width=True)

                if quiz_submitted:
                    with st.spinner("Scoring..."):
                        result = api_post(f"/api/quizzes/{quiz['quiz_id']}/submit", {
                            "quiz_id": quiz["quiz_id"],
                            "answers": answers,
                        })

                    if result:
                        score_pct = result.get("score", 0)
                        correct = result.get("correct", 0)
                        total = result.get("total", 0)

                        if score_pct >= 0.75:
                            st.balloons()
                            st.success(f"**{correct}/{total} correct ({score_pct:.0%})**")
                        elif score_pct >= 0.5:
                            st.warning(f"**{correct}/{total} correct ({score_pct:.0%})**")
                        else:
                            st.error(f"**{correct}/{total} correct ({score_pct:.0%})**")

                        mc1, mc2 = st.columns(2)
                        mc1.metric("Mastery Before", f"{result.get('mastery_before', 0):.0%}")
                        mc2.metric("Mastery After", f"{result.get('mastery_after', 0):.0%}",
                                   delta=f"{result.get('mastery_after', 0) - result.get('mastery_before', 0):+.0%}")

                        st.info(result.get("message", ""))

                        frontiers = result.get("new_frontiers", [])
                        if frontiers:
                            st.markdown("**New Frontier Concepts:**")
                            for f in frontiers:
                                st.markdown(f"- {f['name']} ({f.get('domain', '?')})")


# ══════════════════════════════════════════════════════════════════
# AUDIO
# ══════════════════════════════════════════════════════════════════
elif page == "🎧 Audio":
    st.title("🎧 Audio Lessons")
    st.caption("Generate podcast-style audio for any concept using MiniMax TTS.")

    graph = api_get("/api/graph/full")
    if not graph or not graph.get("nodes"):
        st.info("No concepts yet. Go to **🔍 Discover** to add a topic first.")
        st.stop()

    nodes = graph["nodes"]
    concept_map = {n["id"]: n for n in nodes}
    selected_id = st.selectbox(
        "Pick a concept",
        options=[n["id"] for n in nodes],
        format_func=lambda x: f"{concept_map[x]['name']} ({concept_map[x]['domain']})",
        key="audio_concept",
    )

    if st.button("🎙️ Generate Audio Lesson", type="primary"):
        with st.spinner("Generating audio (auto-generates lesson if needed)..."):
            start = time.time()
            audio = api_post("/api/audio/generate", {"concept_id": selected_id})
            elapsed = time.time() - start

        if audio:
            st.success(f"Audio generated in {elapsed:.1f}s — Duration: {audio.get('duration_seconds', '?')}s")
            audio_url = audio.get("audio_url", "")
            if audio_url:
                full_url = f"{API}{audio_url}" if audio_url.startswith("/") else audio_url
                st.audio(full_url)

    # Audio Library
    st.markdown("---")
    st.markdown("### Library")
    library = api_get("/api/audio/library")
    if library:
        for item in library:
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**{item.get('concept_name', '?')}**")
                    st.caption(f"{item.get('domain', '?')} · {item.get('duration_seconds', 0)}s")
                with col2:
                    audio_url = item.get("audio_url", "")
                    if audio_url:
                        full_url = f"{API}{audio_url}" if audio_url.startswith("/") else audio_url
                        st.audio(full_url)
    else:
        st.caption("No audio lessons yet. Generate one above!")
