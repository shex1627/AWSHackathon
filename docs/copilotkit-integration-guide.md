# Hackathon Guide: CopilotKit Integration

Quick-start guide for building AI copilots in your React app using CopilotKit.

---

## Table of Contents

1. [What is CopilotKit?](#what-is-copilotkit)
2. [Installation](#installation)
3. [Quick Start (5 Minutes)](#quick-start-5-minutes)
4. [Chat UI Components](#chat-ui-components)
5. [useCopilotAction — Let the AI Do Things](#usecopilotaction--let-the-ai-do-things)
6. [useCopilotReadable — Give the AI Context](#usecopilotreadable--give-the-ai-context)
7. [CopilotTextarea — AI Autocomplete](#copilottextarea--ai-autocomplete)
8. [Generative UI](#generative-ui)
9. [Backend Setup (Self-Hosted)](#backend-setup-self-hosted)
10. [CoAgents (LangGraph Integration)](#coagents-langgraph-integration)
11. [Full Example: AI Todo App](#full-example-ai-todo-app)
12. [Hackathon Tips](#hackathon-tips)

---

## What is CopilotKit?

CopilotKit is an **open-source (MIT) framework** for building AI copilots in React apps. It provides:

- **Pre-built chat UIs** — popup, sidebar, or embedded chat components
- **Action hooks** — let the AI call functions and manipulate your app state
- **Context hooks** — make your app state visible to the AI
- **AI-powered textarea** — drop-in autocomplete for any text input
- **Generative UI** — AI responses render as custom React components
- **Human-in-the-loop** — approval workflows where the AI pauses for user confirmation
- **Multiple LLM adapters** — OpenAI, Anthropic, Groq, Google with one-line swaps
- **CoAgents** — connect LangGraph agents to your frontend with shared state

**Why for hackathons:** Get a polished AI chat interface and app integration in minutes. Focus on your unique application logic instead of building AI infrastructure.

---

## Installation

### NPM Packages

```bash
# Core + UI (minimum required)
npm install @copilotkit/react-core @copilotkit/react-ui

# AI-powered textarea (optional)
npm install @copilotkit/react-textarea

# Backend runtime (for self-hosted — skip if using Copilot Cloud)
npm install @copilotkit/runtime
```

### CLI Scaffold (Fastest Start)

```bash
# Initialize in an existing Next.js project
npx copilotkit@latest init

# Or create a new project from scratch
npx copilotkit@latest create -f next
```

### Import Styles (Required!)

```typescript
// In your root layout or global CSS file
import "@copilotkit/react-ui/styles.css";

// If using CopilotTextarea
import "@copilotkit/react-textarea/styles.css";
```

---

## Quick Start (5 Minutes)

### Step 1: Wrap Your App with the Provider

**Option A — Copilot Cloud (zero backend setup):**

```typescript
// app/layout.tsx
import { CopilotKit } from "@copilotkit/react-core";
import "@copilotkit/react-ui/styles.css";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <CopilotKit publicApiKey="your-copilot-cloud-key">
          {children}
        </CopilotKit>
      </body>
    </html>
  );
}
```

**Option B — Self-hosted (points to your own backend):**

```typescript
<CopilotKit runtimeUrl="/api/copilotkit">
  {children}
</CopilotKit>
```

### Step 2: Add a Chat UI

```typescript
// app/page.tsx
"use client";
import { CopilotPopup } from "@copilotkit/react-ui";

export default function Home() {
  return (
    <div>
      <h1>My App</h1>
      <CopilotPopup
        instructions="You are a helpful assistant for this application."
        labels={{
          title: "AI Assistant",
          initial: "Hi! How can I help you?",
        }}
      />
    </div>
  );
}
```

That's it — you have a working AI chat in your app.

---

## Chat UI Components

CopilotKit provides three pre-built chat layouts:

### CopilotPopup — Floating Chat Bubble

```typescript
import { CopilotPopup } from "@copilotkit/react-ui";

<CopilotPopup
  instructions="You are a helpful assistant."
  labels={{
    title: "Assistant",
    initial: "Need any help?",
  }}
/>
```

Best for: Most hackathon projects. Unobtrusive, always accessible.

### CopilotSidebar — Fixed Side Panel

```typescript
import { CopilotSidebar } from "@copilotkit/react-ui";

<CopilotSidebar
  instructions="You are a helpful assistant."
  labels={{
    title: "AI Copilot",
    initial: "What would you like to do?",
  }}
/>
```

Best for: Apps where the AI is a primary interaction mode (dashboards, editors).

### CopilotChat — Embeddable Component

```typescript
import { CopilotChat } from "@copilotkit/react-ui";

<CopilotChat
  instructions="You are a helpful assistant."
  labels={{
    title: "Chat",
    initial: "Ask me anything!",
  }}
/>
```

Best for: Custom layouts where you want to place the chat anywhere in your UI.

---

## useCopilotAction — Let the AI Do Things

This is the core hook that gives the AI the ability to **perform actions** in your app.

### Basic Action

```typescript
import { useCopilotAction } from "@copilotkit/react-core";

function MyComponent() {
  useCopilotAction({
    name: "addItem",
    description: "Add a new item to the list",
    parameters: [
      {
        name: "title",
        type: "string",
        description: "The item title",
      },
      {
        name: "priority",
        type: "string",
        description: "Priority level: low, medium, or high",
      },
    ],
    handler: async ({ title, priority }) => {
      // This runs when the AI decides to use this action
      addItemToList({ title, priority });
    },
  });

  return <div>...</div>;
}
```

### Action with Multiple Parameter Types

```typescript
useCopilotAction({
  name: "createTask",
  description: "Create a new task with details",
  parameters: [
    { name: "title", type: "string", description: "Task title" },
    { name: "dueDate", type: "string", description: "Due date in YYYY-MM-DD format" },
    { name: "urgent", type: "boolean", description: "Whether the task is urgent" },
    { name: "assignees", type: "string[]", description: "List of people to assign" },
  ],
  handler: async ({ title, dueDate, urgent, assignees }) => {
    await createTask({ title, dueDate, urgent, assignees });
  },
});
```

### Human-in-the-Loop (Wait for User Approval)

```typescript
useCopilotAction({
  name: "deleteAllItems",
  description: "Delete all items from the list",
  parameters: [],
  renderAndWaitForResponse: ({ respond, status }) =>
    status !== "complete" ? (
      <div className="p-4 border rounded">
        <p>Are you sure you want to delete all items?</p>
        <button onClick={() => respond?.({ approved: true })}>
          Yes, delete all
        </button>
        <button onClick={() => respond?.({ approved: false })}>
          Cancel
        </button>
      </div>
    ) : null,
});
```

---

## useCopilotReadable — Give the AI Context

Makes your app state visible to the AI so it can reason about what's happening.

```typescript
import { useCopilotReadable } from "@copilotkit/react-core";

function TaskList() {
  const [tasks, setTasks] = useState([]);
  const [filter, setFilter] = useState("all");

  // The AI now knows about the current tasks
  useCopilotReadable({
    description: "The current list of tasks",
    value: tasks,
  });

  // The AI knows what filter is active
  useCopilotReadable({
    description: "The current filter setting",
    value: filter,
  });

  return <div>...</div>;
}
```

Now when a user says "How many tasks do I have?" or "Add a task similar to the first one", the AI has the context to answer accurately.

---

## CopilotTextarea — AI Autocomplete

A drop-in `<textarea>` replacement with AI-powered autocompletions:

```typescript
import { CopilotTextarea } from "@copilotkit/react-textarea";
import "@copilotkit/react-textarea/styles.css";
import { useState } from "react";

function EmailComposer() {
  const [text, setText] = useState("");

  return (
    <CopilotTextarea
      className="w-full p-4 border rounded"
      value={text}
      onValueChange={setText}
      placeholder="Start writing..."
      autosuggestionsConfig={{
        textareaPurpose: "the body of an email message",
        chatApiConfigs: {},
      }}
    />
  );
}
```

The AI provides inline suggestions as you type, similar to GitHub Copilot but for any text input in your app.

---

## Generative UI

Actions can render custom React components in the chat instead of plain text:

```typescript
useCopilotAction({
  name: "showWeather",
  description: "Show weather information for a city",
  parameters: [
    { name: "city", type: "string", description: "City name" },
  ],
  handler: async ({ city }) => {
    const data = await fetchWeather(city);
    return data;
  },
  render: ({ status, args, result }) => {
    if (status === "inProgress") {
      return <div className="animate-pulse">Loading weather for {args.city}...</div>;
    }
    if (status === "complete" && result) {
      return (
        <div className="p-4 bg-blue-50 rounded-lg">
          <h3 className="font-bold">{result.city}</h3>
          <p>{result.temperature}F - {result.condition}</p>
        </div>
      );
    }
    return null;
  },
});
```

When the user asks "What's the weather in SF?", instead of a text response, they see a styled weather card rendered directly in the chat.

---

## Backend Setup (Self-Hosted)

If you're not using Copilot Cloud, set up a backend endpoint.

### Next.js App Router

Create `app/api/copilotkit/route.ts`:

```typescript
import {
  CopilotRuntime,
  OpenAIAdapter,
  copilotRuntimeNextJSAppRouterEndpoint,
} from "@copilotkit/runtime";
import { NextRequest } from "next/server";

const serviceAdapter = new OpenAIAdapter();
const runtime = new CopilotRuntime();

export const POST = async (req: NextRequest) => {
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
    runtime,
    serviceAdapter,
    endpoint: "/api/copilotkit",
  });
  return handleRequest(req);
};
```

Add to `.env.local`:

```
OPENAI_API_KEY=sk-...
```

### Available LLM Adapters

```typescript
import {
  OpenAIAdapter,      // GPT-4, GPT-4o, etc.
  AnthropicAdapter,   // Claude
  GroqAdapter,        // Llama, Mixtral (fast + free tier)
  GoogleGenerativeAIAdapter, // Gemini
} from "@copilotkit/runtime";

// Examples:
const adapter = new OpenAIAdapter();                    // Uses OPENAI_API_KEY
const adapter = new AnthropicAdapter();                 // Uses ANTHROPIC_API_KEY
const adapter = new GroqAdapter({ model: "llama3-70b-8192" }); // Uses GROQ_API_KEY
const adapter = new GoogleGenerativeAIAdapter();        // Uses GOOGLE_API_KEY
```

### Backend Actions (Server-Side)

Define actions that run server-side for DB operations, API calls, etc.:

```typescript
const runtime = new CopilotRuntime({
  actions: [
    {
      name: "fetchUserData",
      description: "Fetch user data from the database",
      parameters: [
        { name: "userId", type: "string", description: "The user ID" },
      ],
      handler: async ({ userId }) => {
        const user = await db.users.findOne({ id: userId });
        return user;
      },
    },
  ],
});
```

---

## CoAgents (LangGraph Integration)

CoAgents connect **LangGraph agents** (Python or JS) to your React frontend with shared state and real-time UI updates.

### Architecture

```
React Frontend  <-->  CopilotKit Runtime  <-->  LangGraph Agent (Python/JS)
   (useCoAgent)         (AG-UI Protocol)         (StateGraph)
```

### Frontend Hook

```typescript
import { useCoAgent } from "@copilotkit/react-core";

interface AgentState {
  title: string;
  results: string[];
  status: string;
}

function AgentUI() {
  const { state, setState, run } = useCoAgent<AgentState>({
    name: "research_agent",
    initialState: { title: "", results: [], status: "idle" },
  });

  return (
    <div>
      <h2>{state.title}</h2>
      <p>Status: {state.status}</p>
      <ul>
        {state.results.map((r, i) => <li key={i}>{r}</li>)}
      </ul>
      <button onClick={() => run("Research AI trends")}>Start Research</button>
    </div>
  );
}
```

### Render Agent State in Chat

```typescript
import { useCoAgentStateRender } from "@copilotkit/react-core";

useCoAgentStateRender({
  name: "research_agent",
  render: ({ state }) => {
    if (state.status === "researching") {
      return <div className="animate-pulse">Researching: {state.title}...</div>;
    }
    return null;
  },
});
```

### Run the Stack

```bash
# 1. Start the LangGraph agent
langgraph up

# 2. Create a dev tunnel
npx copilotkit@latest dev --port 8123

# 3. Run the Next.js frontend
npm run dev
```

---

## Full Example: AI Todo App

A complete working example with actions, readable state, and chat UI.

### Layout (`app/layout.tsx`)

```typescript
import { CopilotKit } from "@copilotkit/react-core";
import "@copilotkit/react-ui/styles.css";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <CopilotKit runtimeUrl="/api/copilotkit">
          {children}
        </CopilotKit>
      </body>
    </html>
  );
}
```

### Page (`app/page.tsx`)

```typescript
"use client";

import { useState } from "react";
import { CopilotPopup } from "@copilotkit/react-ui";
import { useCopilotReadable, useCopilotAction } from "@copilotkit/react-core";

interface Todo {
  id: number;
  text: string;
  done: boolean;
}

export default function TodoApp() {
  const [todos, setTodos] = useState<Todo[]>([]);

  // Make todos visible to the AI
  useCopilotReadable({
    description: "The current list of todo items",
    value: todos,
  });

  // Let the AI add todos
  useCopilotAction({
    name: "addTodo",
    description: "Add a new todo item to the list",
    parameters: [
      { name: "text", type: "string", description: "The todo item text" },
    ],
    handler: async ({ text }) => {
      setTodos((prev) => [...prev, { id: Date.now(), text, done: false }]);
    },
  });

  // Let the AI toggle todos
  useCopilotAction({
    name: "toggleTodo",
    description: "Toggle a todo item as done or not done",
    parameters: [
      { name: "id", type: "number", description: "The todo item ID" },
    ],
    handler: async ({ id }) => {
      setTodos((prev) =>
        prev.map((t) => (t.id === id ? { ...t, done: !t.done } : t))
      );
    },
  });

  // Let the AI delete todos
  useCopilotAction({
    name: "deleteTodo",
    description: "Delete a todo item from the list",
    parameters: [
      { name: "id", type: "number", description: "The todo item ID" },
    ],
    handler: async ({ id }) => {
      setTodos((prev) => prev.filter((t) => t.id !== id));
    },
  });

  return (
    <div className="max-w-md mx-auto mt-10">
      <h1 className="text-2xl font-bold mb-4">AI Todo App</h1>

      {/* Manual input */}
      <input
        type="text"
        placeholder="Add a todo..."
        className="w-full p-2 border rounded mb-4"
        onKeyDown={(e) => {
          if (e.key === "Enter" && e.currentTarget.value) {
            setTodos((prev) => [
              ...prev,
              { id: Date.now(), text: e.currentTarget.value, done: false },
            ]);
            e.currentTarget.value = "";
          }
        }}
      />

      {/* Todo list */}
      <ul className="space-y-2">
        {todos.map((todo) => (
          <li
            key={todo.id}
            className={`p-2 border rounded flex justify-between ${
              todo.done ? "line-through opacity-50" : ""
            }`}
          >
            <span
              onClick={() =>
                setTodos((prev) =>
                  prev.map((t) =>
                    t.id === todo.id ? { ...t, done: !t.done } : t
                  )
                )
              }
              className="cursor-pointer"
            >
              {todo.text}
            </span>
            <button
              onClick={() =>
                setTodos((prev) => prev.filter((t) => t.id !== todo.id))
              }
              className="text-red-500"
            >
              X
            </button>
          </li>
        ))}
      </ul>

      {/* AI Chat */}
      <CopilotPopup
        instructions="You are a helpful todo list assistant. You can add, toggle, and delete todo items. Always confirm what you did."
        labels={{
          title: "Todo Assistant",
          initial: "What would you like to add to your todo list?",
        }}
      />
    </div>
  );
}
```

### API Route (`app/api/copilotkit/route.ts`)

```typescript
import {
  CopilotRuntime,
  OpenAIAdapter,
  copilotRuntimeNextJSAppRouterEndpoint,
} from "@copilotkit/runtime";
import { NextRequest } from "next/server";

const serviceAdapter = new OpenAIAdapter();
const runtime = new CopilotRuntime();

export const POST = async (req: NextRequest) => {
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
    runtime,
    serviceAdapter,
    endpoint: "/api/copilotkit",
  });
  return handleRequest(req);
};
```

---

## Hackathon Tips

### Quick-Start Checklist

1. `npx copilotkit@latest init` in your Next.js project
2. Add `OPENAI_API_KEY` to `.env.local`
3. Wrap app with `<CopilotKit>`
4. Drop in `<CopilotPopup>` or `<CopilotSidebar>`
5. Use `useCopilotReadable` to expose app state
6. Use `useCopilotAction` to let the AI modify your app
7. Add `render` props for Generative UI (the "wow factor")

### What Impresses Judges

| Feature | How |
|---------|-----|
| **AI-driven UI** | Actions that directly modify the app (not just chat) |
| **Generative UI** | Custom React components rendered in chat responses |
| **Human-in-the-loop** | Approval dialogs before destructive actions |
| **Context awareness** | AI that "knows" about the current app state |
| **Multiple LLM backends** | Show adapter flexibility |

### Architecture Decision

| Approach | When to Use |
|----------|-------------|
| **Copilot Cloud** | Fastest setup, no backend needed. Use for rapid prototyping |
| **Self-hosted (OpenAI)** | Full control, custom backend actions. Use for most hackathon projects |
| **Self-hosted (Groq)** | Free tier + blazing fast inference. Budget-friendly option |
| **CoAgents (LangGraph)** | Complex multi-step agent workflows. Advanced projects |

### Common Pitfalls

- **Missing CSS import** — Must import `@copilotkit/react-ui/styles.css` or the chat UI won't render
- **"use client" directive** — CopilotKit hooks only work in client components
- **Provider placement** — `<CopilotKit>` must wrap any component using CopilotKit hooks
- **Action descriptions** — Write clear descriptions; the AI uses them to decide when to call each action
- **Groq rate limits** — Free tier has limits; switch to a paid key if you hit them during demo

### Useful Links

- [CopilotKit Docs](https://docs.copilotkit.ai/)
- [CopilotKit GitHub](https://github.com/CopilotKit/CopilotKit) (28k+ stars)
- [Quickstart Guide](https://docs.copilotkit.ai/direct-to-llm/guides/quickstart)
- [useCopilotAction Reference](https://docs.copilotkit.ai/reference/hooks/useCopilotAction)
- [useCopilotReadable Reference](https://docs.copilotkit.ai/reference/hooks/useCopilotReadable)
- [CopilotRuntime Reference](https://docs.copilotkit.ai/reference/classes/CopilotRuntime)
- [CoAgents / LangGraph Integration](https://docs.copilotkit.ai/coagents)
- [AG-UI Protocol](https://docs.copilotkit.ai/ag-ui-protocol)
