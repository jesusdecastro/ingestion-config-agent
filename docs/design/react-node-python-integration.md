# React + Node.js + Python Integration Architecture

## Overview

The ODCS IDE uses a **three-tier architecture** to separate concerns and leverage the best tools for each layer:

1. **Frontend (React)**: Modern UI with TypeScript
2. **API Layer (Node.js)**: WebSocket server and routing
3. **Backend (Python)**: AI agent and business logic

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     User Browser                             │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │         React App (Port 5173)                      │    │
│  │  - Monaco Editor                                   │    │
│  │  - Chat Interface                                  │    │
│  │  - Template Selector                               │    │
│  │  - Zustand State Management                        │    │
│  └────────────────────────────────────────────────────┘    │
│                          │                                   │
│                          │ WebSocket                         │
│                          ▼                                   │
└─────────────────────────────────────────────────────────────┘
                           │
                           │
┌──────────────────────────┼───────────────────────────────────┐
│                          │                                   │
│  ┌───────────────────────▼──────────────────────────────┐   │
│  │      Node.js API Server (Port 3000)                  │   │
│  │  - Fastify Framework                                 │   │
│  │  - WebSocket Handler                                 │   │
│  │  - Route Management                                  │   │
│  │  - CORS Configuration                                │   │
│  └──────────────────────────────────────────────────────┘   │
│                          │                                   │
│                          │ HTTP/REST                         │
│                          ▼                                   │
│  ┌───────────────────────────────────────────────────