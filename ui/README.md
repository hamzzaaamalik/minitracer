# Mini Tracer UI

Next.js frontend for the Mini Tracer investigation system.

## Quick Start

```bash
# Install dependencies
npm install

# Run development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## Features

- **Alert Input**: Paste alert JSON or use example alerts
- **Real-time Investigation**: Calls backend API
- **Results Display**: Tabbed interface showing:
  - Summary (RCA + Fixes)
  - Hypotheses (with verdicts)
  - Evidence (artifact citations)
  - Trace (execution timeline)
  - Raw JSON output

## Requirements

- Node.js 18+
- Backend API running on `http://localhost:8000`

## Build

```bash
npm run build
npm start
```
