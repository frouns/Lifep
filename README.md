# LIFE: A Second Brain Application

LIFE is a comprehensive second-brain application designed to help you organize your knowledge, manage your tasks, and keep track of your schedule. It combines a powerful knowledge base with task management and calendar integration to create a single, unified system for managing your life.

## Vision

The vision for LIFE is to create a beautiful, intuitive, and powerful application that helps people to:

*   **Capture and organize their knowledge:** Create a personal knowledge base with notes, backlinks, and daily notes.
*   **Manage their tasks:** Keep track of their to-dos with a simple, yet effective task management system.
*   **Stay on top of their schedule:** Integrate with Google Calendar to view and manage their events.
*   **Gain insights into their finances and habits:** (Future) Track their finances and habits to gain a better understanding of their life.

LIFE is designed to be a long-term project, with a focus on quality, performance, and user experience. It will be built with a modern tech stack and deployed on a reliable infrastructure.

## Features

*   **Knowledge Base:** Markdown notes, [[wiki-links]], backlinks, daily notes, and templates.
*   **Task Management:** Inline `/todo` parsing, toggleable task status, and a centralized task view.
*   **Full-text Search:** Fast and efficient search powered by Whoosh (initially) and later PostgreSQL.
*   **Google Calendar Integration:** OAuth2 authentication, calendar event fetching, and a calendar view.
*   **Finance and Habits:** (Placeholder for future development)

## Tech Stack

*   **Backend:** Python 3.12, FastAPI, Pydantic, SQLAlchemy, PostgreSQL, uvicorn
*   **Frontend:** React + Vite, Axios, FullCalendar
*   **Authentication:** `google-api-python-client`, `google-auth-oauthlib`
*   **Infrastructure:** Docker, Render, Vercel
*   **Testing:** `unittest` + FastAPI `TestClient`

## Phased Development

The development of LIFE will be divided into the following phases:

1.  **Core & Tests:** Implement the core data models and business logic for the knowledge base, along with a comprehensive test suite.
2.  **API:** Build a FastAPI-based API for interacting with the core application.
3.  **Frontend MVP:** Create a minimal viable product for the frontend, including a note editor, note list, and daily note view.
4.  **Tasks:** Add task management features, including `/todo` parsing and a dedicated tasks view.
5.  **Wiki-links:** Implement wiki-link parsing and navigation.
6.  **Search v1:** Integrate Whoosh for full-text search.
7.  **DB & Docker:** Migrate from Whoosh to PostgreSQL for search and dockerize the application.
8.  **Deployment:** Deploy the backend to Render and the frontend to Vercel.
9.  **Google Calendar:** Add Google Calendar integration for viewing events.

This phased approach will allow for iterative development and continuous feedback, ensuring that the final product is of the highest quality.