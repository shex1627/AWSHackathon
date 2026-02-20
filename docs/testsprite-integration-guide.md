# Hackathon Guide: TestSprite AI Testing Integration

Quick-start guide for integrating TestSprite's autonomous AI testing agent into your hackathon project.

---

## Table of Contents

1. [What is TestSprite?](#what-is-testsprite)
2. [Setup & API Key](#setup--api-key)
3. [Installation (MCP)](#installation-mcp)
4. [Running Your First Test](#running-your-first-test)
5. [MCP Tools Reference](#mcp-tools-reference)
6. [Frontend Testing](#frontend-testing)
7. [Backend / API Testing](#backend--api-testing)
8. [Auto-Fix Workflow](#auto-fix-workflow)
9. [Web Portal (No IDE)](#web-portal-no-ide)
10. [Hackathon Tips](#hackathon-tips)

---

## What is TestSprite?

TestSprite is an **AI-powered, fully autonomous testing agent** that automates the entire testing lifecycle for web applications — from test planning and code generation to execution, debugging, and reporting. Zero manual test scripting required.

**What it does:**

1. Analyzes your codebase and product requirements
2. Generates comprehensive test plans automatically
3. Writes executable test scripts (Python + Playwright)
4. Runs them in a cloud sandbox
5. Delivers detailed reports with screenshots, videos, logs, and AI-suggested fixes

**What it tests:**

| Layer | Coverage |
|-------|----------|
| **Frontend/UI** | User flows, forms, navigation, visual regression, accessibility |
| **Backend/APIs** | REST endpoints, error handling, auth, boundary testing, load, concurrency |
| **Cross-cutting** | Authentication flows, end-to-end workflows |

**Why for hackathons:** Focus on building features, let TestSprite handle testing. The generated HTML reports and video recordings serve as strong proof of code quality for judges.

---

## Setup & API Key

### Step 1: Create a Free Account

1. Go to [https://www.testsprite.com/auth/cognito/sign-up](https://www.testsprite.com/auth/cognito/sign-up)
2. Sign up (free tier available at $0/month)
3. After login, go to **Settings > API Keys**
4. Click **"New API Key"** and copy the generated key

### Step 2: Prerequisites

| Requirement | Version |
|-------------|---------|
| Node.js | >= 22 |
| IDE | Cursor, VS Code, Claude Code, Windsurf, Trae, or GitHub Copilot |
| Your app | Running locally on standard ports |

Check your Node version:

```bash
node --version
# Should be v22.x.x or higher
```

---

## Installation (MCP)

TestSprite integrates via MCP (Model Context Protocol) into your IDE's AI assistant.

### Claude Code

```bash
claude mcp add TestSprite --env API_KEY=your_api_key -- npx @testsprite/testsprite-mcp@latest
```

Verify:

```bash
claude mcp list
```

### VS Code

1. Open Command Palette (`Cmd+Shift+P` / `Ctrl+Shift+P`)
2. Run **"MCP: Add Server"**
3. Select **Command (stdio)** type
4. Enter command: `npx @testsprite/testsprite-mcp@latest`
5. Name it "TestSprite"
6. Set `API_KEY` environment variable to your key
7. Click the start button

### Cursor / Other IDEs (Manual MCP Config)

Add to your IDE's MCP settings file (`mcp.json` or equivalent):

```json
{
  "mcpServers": {
    "TestSprite": {
      "command": "npx",
      "args": ["@testsprite/testsprite-mcp@latest"],
      "env": {
        "API_KEY": "your-api-key-here"
      }
    }
  }
}
```

### Global Install (Alternative)

```bash
npm install -g @testsprite/testsprite-mcp@latest
```

### Cursor-Specific Note

Cursor runs MCP tools in sandbox mode by default. For full functionality, go to **Chat > Auto-Run > Auto-Run Mode** and change to **"Ask Every Time"** or **"Run Everything"**.

---

## Running Your First Test

Once the MCP server is connected, just type in your IDE chat:

```
Help me test this project with TestSprite
```

TestSprite will ask you for:

1. **Testing type:** `frontend` or `backend`
2. **Test scope:** `codebase` (full) or `diff` (only uncommitted changes)
3. **Authentication:** Username/password for frontend, or auth type (Basic, Bearer, API-key, None) for backend
4. **Application URL:** e.g., `http://localhost:5173` or `http://localhost:4000`
5. **PRD (optional):** Upload a product requirements doc — even a rough draft helps

Then TestSprite autonomously:

1. Analyzes your codebase architecture
2. Generates a comprehensive test plan
3. Writes Python + Playwright test scripts
4. Executes them in a cloud sandbox
5. Returns results with screenshots, videos, and a report

---

## MCP Tools Reference

TestSprite provides **8 core tools** via MCP:

| Tool | Purpose |
|------|---------|
| `testsprite_bootstrap_tests` | Initialize testing environment and configuration |
| `testsprite_generate_code_summary` | Analyze codebase architecture -> `code_summary.json` |
| `testsprite_generate_standardized_prd` | Generate standardized PRD -> `standard_prd.json` |
| `testsprite_generate_frontend_test_plan` | Generate frontend test plan -> `frontend_test_plan.json` |
| `testsprite_generate_backend_test_plan` | Generate backend API test plan -> `backend_test_plan.json` |
| `testsprite_generate_code_and_execute` | Generate test code AND execute the full suite |
| `testsprite_open_test_result_dashboard` | Open dashboard to review past runs with recordings |
| `testsprite_rerun_tests` (beta) | Rerun previously generated test cases |

### Step-by-Step Manual Flow

If you want more control, call the tools in sequence:

```
1. "Bootstrap TestSprite for my project at /path/to/project as a frontend project on port 3000"
2. "Generate a code summary with TestSprite"
3. "Generate a standardized PRD with TestSprite"
4. "Generate a frontend test plan with TestSprite"
5. "Generate test code and execute with TestSprite"
6. "Open the TestSprite test result dashboard"
```

---

## Frontend Testing

### What Gets Tested

- Login and authentication flows
- Navigation and routing
- Form submissions and validation
- Button clicks and user interactions
- Visual layout and responsiveness
- Accessibility (a11y) checks
- Error states and edge cases

### Example Prompt

```
Bootstrap TestSprite for my React app running on http://localhost:5173.
Test type: frontend, scope: codebase.
Login credentials: user@example.com / password123
```

### Generated Output

```
testsprite_tests/
  code_summary.json
  standard_prd.json
  frontend_test_plan.json
  TC001_Login_Success.py
  TC002_Dashboard_Navigation.py
  TC003_Form_Validation.py
  TC004_Error_Handling.py
  test_report.md
  test_report.html
  config.json
```

Each `.py` file is a standalone Playwright test that can be reused in CI/CD.

---

## Backend / API Testing

### What Gets Tested

- RESTful endpoint functionality
- HTTP status codes and response formats
- Authentication and authorization
- Input validation and boundary testing
- Error handling and edge cases
- Response time and performance
- Concurrency behavior

### Example Prompt

```
Bootstrap TestSprite for my Express API running on http://localhost:4000.
Test type: backend, scope: codebase.
Auth type: Bearer token.
```

---

## Auto-Fix Workflow

After tests run and some fail, ask TestSprite to fix the issues:

```
Please fix the codebase based on TestSprite testing results
```

TestSprite will:

1. Identify failing tests and root causes
2. Patch your application code
3. Rerun validation tests
4. Iterate until resolution

### Test Only Recent Changes

```
Test only my uncommitted code changes with TestSprite
```

This uses `testScope: "diff"` to focus on changed code only — faster and more targeted.

---

## Web Portal (No IDE)

If you prefer a browser-based approach:

1. Log in at [https://www.testsprite.com](https://www.testsprite.com)
2. Go to **Overview > Create New Test**
3. Select **Front-End (UI) Testing** or **Back-End (APIs) Testing**
4. Enter your app URL and authentication details
5. TestSprite generates and runs tests automatically
6. Review results with live preview, recordings, and AI-suggested fixes

---

## Hackathon Tips

### 5-Minute Quick Start

```bash
# 1. Check Node version (needs >= 22)
node --version

# 2. Sign up at https://www.testsprite.com/auth/cognito/sign-up

# 3. Get API key from Settings > API Keys

# 4. Add to Claude Code
claude mcp add TestSprite --env API_KEY=your_api_key -- npx @testsprite/testsprite-mcp@latest

# 5. Start your app
cd /path/to/your/project && npm run dev

# 6. In your IDE chat:
# "Help me test this project with TestSprite"
```

### Why Judges Will Love It

- **Professional test coverage** — shows you care about quality, not just features
- **HTML test reports** — visual, shareable proof of testing
- **Video recordings** — judges can watch the AI test your app
- **Screenshot evidence** — documents exactly what was tested
- **Auto-generated Playwright scripts** — reusable, CI/CD-ready test code

### Recommended Workflow for Hackathons

1. **Build first** — focus on features and core functionality
2. **Test at 75% done** — run TestSprite to catch bugs while you still have time to fix them
3. **Fix critical bugs** — use TestSprite's auto-fix feature
4. **Final test run** — generate a clean report for your submission
5. **Include the report** — add the HTML test report to your demo/presentation

### Key Features Summary

| Feature | Benefit |
|---------|---------|
| Fully autonomous | No test writing needed |
| Cloud sandbox execution | Tests don't interfere with your local env |
| Python + Playwright output | Reusable, CI/CD-ready scripts |
| Rich artifacts | Screenshots, videos, logs for every test |
| Self-healing tests | Auto-detects and repairs failures |
| 10-20 min cycles | Complete testing in minutes |
| Free tier | No cost barrier |

### Common Pitfalls

- **Node.js < 22** — TestSprite requires Node 22+. Upgrade with `nvm install 22`
- **App not running** — Make sure your app is actually running on the port you specify
- **Cursor sandbox mode** — Switch to "Ask Every Time" for full MCP functionality
- **Forgot PRD** — Even a 2-sentence description of what your app does helps TestSprite write better tests

### Useful Links

- [TestSprite Website](https://www.testsprite.com)
- [Documentation](https://docs.testsprite.com)
- [Sign Up (Free)](https://www.testsprite.com/auth/cognito/sign-up)
- [npm Package](https://www.npmjs.com/package/@testsprite/testsprite-mcp)
- [MCP Tools Reference](https://docs.testsprite.com/mcp/core/tools)
- [Installation Guide](https://docs.testsprite.com/mcp/getting-started/installation)
- [First Test Guide](https://docs.testsprite.com/mcp/getting-started/first-test)
