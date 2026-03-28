# Implementation Plan & MVP User Flow

This document outlines the strategic implementation plan, technical architecture, and initial user experience for the social platform.

## 1. Platform Strategy: Website First

The initial platform will be a **web application**, not a native mobile app.

- **Speed of Iteration:** A web app allows for instant deployment of changes and rapid testing of features based on user feedback.
- **Lower Cost & Complexity:** Developing for a single web platform is simpler and more cost-effective than building for both iOS and Android.
- **Easier User Acquisition:** A simple link is a lower barrier to entry for new users than an app download, which is crucial for the initial test market.
- **Platform Independence:** A website is accessible on all devices (desktop, tablet, phone) from day one.

## 2. Phased Implementation Plan

### Phase 1: The "Local Matching Engine" MVP
The goal is to validate the core hypothesis: "Can we successfully match anonymous users for local community-building based on their answers to a series of polls?"

**STATUS: COMPLETE.** The backend for this phase has been fully implemented and tested. The system can register entities, process poll answers, and calculate both general and category-specific similarity scores. The API is ready for a frontend UI.

- **Features:**
    - **Anonymous Accounts & Location:** Simple username/password system with a **mandatory city input** upon registration.
    - **Poll Engine with "Forced Choice":** The core polling experience will use the "pick one of three" mechanism from the start to gather weighted data.
    - **Dynamic Match View:** A UI element that provides users with real-time feedback on their potential number of matches as they answer more polls, creating a sense of progress.
    - **Weighted Identity Vector Creation:** The backend will compute a user's identity vector, giving more weight to the polls they chose to answer.
    - **City-Filtered Matching:** A backend algorithm that runs periodically, first filtering users by city and then calculating similarity to find high-percentage matches.
    - **Group Formation & Chat:** Automatic creation of a private chat room when a small group of highly compatible users in the same city is found.

### Phase 2: Enhancing Community and Identity
- **Features:**
    - **The "Poll Foundry":** Implement the user-submission and upvoting system for new polls, with AI vetting.
    - **Group Tools:** Add AI-powered icebreakers and safety guidelines for meetups.
    - **Group Profiles:** Implement anonymized, aggregate group profiles.

### Phase 3: The AI-Powered Debate Zone
- **Features:**
    - A system for scheduling and signing up for debates.
    - The core AI facilitator for structuring and summarizing debates.

### Phase 4: Scaling and Refinement
- **Features:**
    - **"Identity Drift" Detection:** Implement strategic re-polling to keep user vectors current.
    - **Advanced Recommendation Engine:** The system will learn from user behavior (e.g., leaving groups) to refine future matches.

## 3. High-Level Architecture

A microservices architecture is recommended.

- **Frontend:** A single-page web application (**React** or **Vue.js**).
- **Backend (Microservices):**
    - **User Service:** Manages user accounts and location data.
    - **Poll Service:** Manages and serves polls, ingests answers.
    - **Identity & Matching Service:** The core logic. Computes vectors and runs similarity searches. This service **must use a specialized Vector Database** (e.g., Pinecone, Weaviate) for efficient querying.
    - **Group/Chat Service:** Manages group creation and real-time messaging (**WebSockets**).
    - **AI Gateway Service:** A dedicated service to handle all communication with external LLM APIs.
- **Databases:**
    - **Primary Database (e.g., PostgreSQL):** For structured data (users, polls, groups).
    - **Vector Database (e.g., Pinecone):** For storing and querying identity vectors.

## 4. MVP User Flow: The First 15 Minutes

### Phase 1: The Hook & Onboarding (Minutes 0:00 - 2:00)

*   **[0:00 - 0:30] Landing Page:** Minimalist design with a clear headline: "Find your people in [City]." and a single "Get Started" button.
*   **[0:30 - 1:30] Anonymous Account Creation:** A simple form for Username and Password, with a message reinforcing the platform's commitment to anonymity.
*   **[1:30 - 2:00] Location Commitment:** A mandatory screen where the user must input their city. The UI explains this is essential for local matching.

### Phase 2: The Polling Engine & Progress Loop (Minutes 2:00 - 12:00)

*   **[2:00 - 2:15] Polling Interface:** The user sees the core UI: three poll boxes side-by-side and the "Dynamic Match View" element.
*   **[2:15 - 4:00] First Answers & "Aha!" Moment:** The user answers their first poll by choosing one of the three presented. The polls refresh. After ~5 answers, the Dynamic Match View updates for the first time (e.g., "We've found ~150 people in your city who share some of your core views."). This provides the first moment of payoff.
*   **[4:00 - 12:00] Deep in the Flow:** The user continues the rapid-fire polling process. The Dynamic Match View updates periodically, showing the pool of potential matches getting smaller and more refined (e.g., "~45 people," "~15 people"). This gamifies the experience and motivates the user to continue.

### Phase 3: The Session Goal & Setting Expectations (Minutes 12:00 - 15:00)

*   **[~12:00] Reaching the Initial Threshold:** After ~75-100 polls, a message appears: "Profile Foundation Complete!". It explains that the user has provided enough data and that they will be notified when a group is formed.
*   **[~12:30 onwards] User's Choice:** The user is given the choice to "Keep Polling" to further refine their profile or to be "Done For Now". If they choose the latter, they are taken to a simple dashboard to await their first match notification.