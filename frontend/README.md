# Task Manager Frontend

React + TypeScript frontend for the Task Manager application.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Start the development server:
```bash
npm start
```

The app will open at `http://localhost:3000`.

## Configuration

The frontend is configured to connect to the Flask backend at `http://localhost:5000/api` by default. You can override this by setting the `REACT_APP_API_URL` environment variable.

## Features

- Create new tasks with title and description
- View all tasks in a list
- Edit existing tasks
- Delete tasks with confirmation
- Responsive design with modern UI
- Error handling and loading states

## Project Structure

```
src/
├── components/
│   ├── TaskManager.tsx    # Main component managing task state
│   ├── TaskList.tsx        # Component displaying list of tasks
│   └── TaskForm.tsx        # Form component for creating/editing tasks
├── services/
│   └── api.ts              # API service for backend communication
├── types.ts                # TypeScript type definitions
├── App.tsx                 # Root component
└── index.tsx               # Entry point
```
