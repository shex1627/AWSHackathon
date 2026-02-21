#!/usr/bin/env bash
# ══════════════════════════════════════════════════════════════════
#  Pomodorino API Demo — exercises every user flow via curl
# ══════════════════════════════════════════════════════════════════
set -uo pipefail

BASE="${API_BASE:-http://localhost:8000}"
BLUE='\033[1;34m'
GREEN='\033[1;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
RED='\033[1;31m'
NC='\033[0m'
BOLD='\033[1m'

step=0
step() { step=$((step+1)); echo -e "\n${BLUE}━━━ Step $step: $1 ━━━${NC}"; }
info() { echo -e "${CYAN}  ↳ $1${NC}"; }
ok()   { echo -e "${GREEN}  ✓ $1${NC}"; }
warn() { echo -e "${YELLOW}  ⚠ $1${NC}"; }
fail() { echo -e "${RED}  ✗ $1${NC}"; }

# Pretty-print JSON (fallback to raw if jq missing)
pp() {
  if command -v jq &>/dev/null; then
    jq '.' 2>/dev/null || cat
  else
    cat
  fi
}

# curl wrapper — stores response + HTTP code
api() {
  local method="$1" path="$2" body="${3:-}"
  local url="${BASE}${path}"
  local tmpfile; tmpfile=$(mktemp)
  local http_code

  if [[ -n "$body" ]]; then
    http_code=$(curl -s -w '%{http_code}' -o "$tmpfile" \
      -X "$method" "$url" \
      -H 'Content-Type: application/json' \
      -d "$body")
  else
    http_code=$(curl -s -w '%{http_code}' -o "$tmpfile" \
      -X "$method" "$url")
  fi

  RESP=$(cat "$tmpfile")
  HTTP_CODE="$http_code"
  rm -f "$tmpfile"

  if [[ "$http_code" =~ ^2 ]]; then
    ok "$method $path → $http_code"
  else
    fail "$method $path → $http_code"
  fi
}

echo -e "${BOLD}╔══════════════════════════════════════════════════╗${NC}"
echo -e "${BOLD}║        🍅 Pomodorino API Demo                   ║${NC}"
echo -e "${BOLD}╚══════════════════════════════════════════════════╝${NC}"
echo -e "Target: ${CYAN}$BASE${NC}\n"

# ──────────────────────────────────────────────────
# FLOW 1: Health Check
# ──────────────────────────────────────────────────
step "Health Check"
api GET "/api/health"
echo "$RESP" | pp

# ──────────────────────────────────────────────────
# FLOW 2: Browse the Knowledge Graph
# ──────────────────────────────────────────────────
step "Get Full Knowledge Graph"
api GET "/api/graph/full"
NODES=$(echo "$RESP" | jq '.nodes | length' 2>/dev/null || echo "?")
EDGES=$(echo "$RESP" | jq '.edges | length' 2>/dev/null || echo "?")
info "Graph: $NODES nodes, $EDGES edges"
echo "$RESP" | jq '{stats: .stats, first_3_nodes: [.nodes[:3][] | {id, name, domain, mastery}]}' 2>/dev/null || echo "$RESP" | head -c 500

step "Get Frontier Concepts (ready to learn)"
api GET "/api/graph/frontier"
FRONTIER=$(echo "$RESP" | jq 'length' 2>/dev/null || echo "?")
info "Frontier concepts: $FRONTIER"
echo "$RESP" | jq '[.[:3][] | {id, name, domain}]' 2>/dev/null || echo "$RESP" | head -c 300

step "Get Bridge Connections (cross-domain links)"
api GET "/api/graph/bridges"
BRIDGES=$(echo "$RESP" | jq 'length' 2>/dev/null || echo "?")
info "Bridge edges: $BRIDGES"
echo "$RESP" | jq '.[:]' 2>/dev/null || echo "$RESP" | head -c 300

# ──────────────────────────────────────────────────
# FLOW 3: Discovery — submit a new interest
# ──────────────────────────────────────────────────
step "Submit a New Interest (Discovery Agent)"
info "Interest: 'quantum computing'"
api POST "/api/interests" '{"interest": "quantum computing", "priority": 8, "session_minutes": 15}'
STATUS=$(echo "$RESP" | jq -r '.status' 2>/dev/null || echo "?")
FOUND=$(echo "$RESP" | jq -r '.concepts_found' 2>/dev/null || echo "?")
info "Status: $STATUS — Concepts found: $FOUND"
echo "$RESP" | jq '{status, concepts_found, connections, message, concepts: [.concepts[:3][] | {id, name, domain}]}' 2>/dev/null || echo "$RESP" | head -c 500

step "List All Domains"
api GET "/api/interests"
echo "$RESP" | pp

# ──────────────────────────────────────────────────
# FLOW 4: Explore a Concept
# ──────────────────────────────────────────────────
# Pick a concept ID from the graph
CONCEPT_ID=$(echo "$RESP" | jq -r '.[0].id // empty' 2>/dev/null || true)
if [[ -z "$CONCEPT_ID" ]]; then
  # Fallback: grab first concept from the full graph
  api GET "/api/graph/full"
  CONCEPT_ID=$(echo "$RESP" | jq -r '.nodes[0].id // "neural-networks"' 2>/dev/null || echo "neural-networks")
fi

step "Get Concept Detail: $CONCEPT_ID"
api GET "/api/concepts/$CONCEPT_ID"
echo "$RESP" | jq '{id, name, domain, mastery, difficulty, connections: (.connections | length)}' 2>/dev/null || echo "$RESP" | head -c 400

step "Get Concept Neighborhood (depth=1)"
api GET "/api/concepts/$CONCEPT_ID/neighborhood?depth=1"
NEIGHBORS=$(echo "$RESP" | jq '.nodes | length' 2>/dev/null || echo "?")
info "Neighborhood: $NEIGHBORS nodes around $CONCEPT_ID"

# ──────────────────────────────────────────────────
# FLOW 5: Generate a Lesson
# ──────────────────────────────────────────────────
step "Generate Lesson for: $CONCEPT_ID (Generation Agent)"
api POST "/api/lessons/generate" "{\"concept_id\": \"$CONCEPT_ID\"}"
LESSON_ID=$(echo "$RESP" | jq -r '.id // empty' 2>/dev/null || true)
FORMAT=$(echo "$RESP" | jq -r '.format // "?"' 2>/dev/null)
CONTENT_LEN=$(echo "$RESP" | jq -r '.content_md | length' 2>/dev/null || echo "?")
KEY_CONCEPTS=$(echo "$RESP" | jq -r '.key_concepts // []' 2>/dev/null)
info "Lesson ID: ${LESSON_ID:-none} | Format: $FORMAT | Content: ${CONTENT_LEN} chars"
info "Key concepts: $KEY_CONCEPTS"
# Show first 300 chars of lesson content
echo -e "${CYAN}--- Lesson Preview ---${NC}"
echo "$RESP" | jq -r '.content_md' 2>/dev/null | head -c 300
echo -e "\n${CYAN}--- (truncated) ---${NC}"

# Save content for quiz/audio generation
LESSON_CONTENT=$(echo "$RESP" | jq -r '.content_md // ""' 2>/dev/null || true)

# Retrieve stored lesson if we got an ID
if [[ -n "$LESSON_ID" ]]; then
  step "Retrieve Stored Lesson: $LESSON_ID"
  api GET "/api/lessons/$LESSON_ID"
  info "Retrieved lesson: $(echo "$RESP" | jq -r '.concept_name // "?"' 2>/dev/null)"
fi

# ──────────────────────────────────────────────────
# FLOW 6: Take a Quiz
# ──────────────────────────────────────────────────
step "Generate Quiz (Quiz Agent)"
# Use lesson content if available, otherwise use a short placeholder
if [[ -z "$LESSON_CONTENT" || "$LESSON_CONTENT" == "null" ]]; then
  LESSON_CONTENT="Neural networks are computational models inspired by the brain. They consist of layers of neurons: input, hidden, and output layers. Each neuron applies a weighted sum and an activation function. Training uses backpropagation to adjust weights."
fi
# Escape content for JSON
ESCAPED_CONTENT=$(echo "$LESSON_CONTENT" | python3 -c 'import sys,json; print(json.dumps(sys.stdin.read()))')
api POST "/api/quizzes/generate" "{\"concept_id\": \"$CONCEPT_ID\", \"content_md\": $ESCAPED_CONTENT}"
QUIZ_ID=$(echo "$RESP" | jq -r '.quiz_id // empty' 2>/dev/null || true)
Q_COUNT=$(echo "$RESP" | jq '.questions | length' 2>/dev/null || echo "?")
info "Quiz ID: ${QUIZ_ID:-none} | Questions: $Q_COUNT"

# Show the questions
echo "$RESP" | jq '[.questions[] | {question: .question, options: .options}]' 2>/dev/null || echo "$RESP" | head -c 500

if [[ -n "$QUIZ_ID" ]]; then
  step "Submit Quiz Answers (all A's — let's see how we do)"
  api POST "/api/quizzes/$QUIZ_ID/submit" "{\"quiz_id\": \"$QUIZ_ID\", \"answers\": [\"A\", \"B\", \"C\", \"D\"]}"
  SCORE=$(echo "$RESP" | jq -r '.score // "?"' 2>/dev/null)
  CORRECT=$(echo "$RESP" | jq -r '.correct // "?"' 2>/dev/null)
  TOTAL=$(echo "$RESP" | jq -r '.total // "?"' 2>/dev/null)
  MASTERY_BEFORE=$(echo "$RESP" | jq -r '.mastery_before // "?"' 2>/dev/null)
  MASTERY_AFTER=$(echo "$RESP" | jq -r '.mastery_after // "?"' 2>/dev/null)
  info "Score: $CORRECT/$TOTAL ($SCORE) | Mastery: $MASTERY_BEFORE → $MASTERY_AFTER"
  echo "$RESP" | jq '{score, correct, total, mastery_before, mastery_after, message, new_frontiers}' 2>/dev/null || echo "$RESP"
fi

# ──────────────────────────────────────────────────
# FLOW 7: Audio Generation (Commute Mode)
# ──────────────────────────────────────────────────
step "Generate Audio Lesson (Audio Agent → MiniMax TTS)"
api POST "/api/audio/generate" "{\"concept_id\": \"$CONCEPT_ID\", \"content_md\": $ESCAPED_CONTENT}"
AUDIO_URL=$(echo "$RESP" | jq -r '.audio_url // "none"' 2>/dev/null)
DURATION=$(echo "$RESP" | jq -r '.duration_seconds // "?"' 2>/dev/null)
info "Audio URL: $AUDIO_URL | Duration: ${DURATION}s"
echo "$RESP" | pp

step "Get Audio Library"
api GET "/api/audio/library"
LIB_COUNT=$(echo "$RESP" | jq 'length' 2>/dev/null || echo "?")
info "Audio library: $LIB_COUNT items"
echo "$RESP" | jq '[.[:3][] | {concept_name, domain, duration_seconds}]' 2>/dev/null || echo "$RESP" | head -c 300

# ──────────────────────────────────────────────────
# FLOW 8: Recommendations
# ──────────────────────────────────────────────────
step "Get Learning Recommendations (Recommendation Agent)"
api GET "/api/recommendations"
REC_COUNT=$(echo "$RESP" | jq 'length' 2>/dev/null || echo "?")
info "Recommendations: $REC_COUNT"
echo "$RESP" | jq '[.[] | {name, reason, domain, lesson_type, duration_minutes}]' 2>/dev/null || echo "$RESP"

# ──────────────────────────────────────────────────
# Summary
# ──────────────────────────────────────────────────
echo -e "\n${BOLD}╔══════════════════════════════════════════════════╗${NC}"
echo -e "${BOLD}║        Demo Complete — $step steps executed        ║${NC}"
echo -e "${BOLD}╚══════════════════════════════════════════════════╝${NC}"
echo -e "
${GREEN}Flows demonstrated:${NC}
  1. Health check
  2. Knowledge graph (full / frontier / bridges)
  3. Discovery (new interest → concept subgraph)
  4. Concept detail + neighborhood
  5. Lesson generation (markdown content)
  6. Quiz (generate → submit → mastery update)
  7. Audio (TTS generation → library)
  8. Recommendations (personalized next steps)

${YELLOW}Note:${NC} With real agents (AWS Bedrock), steps 3/5/6/7/8
      will call Claude 3.5 Haiku and produce real content.
      Without credentials, mock data is returned.
"
