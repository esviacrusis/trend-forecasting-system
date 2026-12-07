# AI Assistant Feature Specification

**Project:** The Fashion Agents: AI Fashion Trend Analysis  
**Feature:** Home-page conversational assistant  
**Option:** 2 — Functional assistant connected to project data  
**Document status:** Proposed / Planning  
**Document date:** November 12, 2026  
**Implementation status:** Not yet implemented

## 1. Purpose

This document defines a proposed conversational assistant for the Home section of the Streamlit application. The assistant will answer questions using the project's database results and approved local reference documents.

The first version will focus on reliable, project-grounded answers about trends, colors, forecasts, social signals, and system methods. It will not claim that a result exists when the required data is unavailable.

## 2. User experience

The Home section will include an AI-assistant-style dialog containing:

- A welcome message
- A conversation history for the current session
- A text input field
- Assistant responses presented as chat messages
- Suggested questions for common tasks
- Optional navigation buttons to related dashboard pages

Suggested prompts include:

- “What colors are trending?”
- “What is the latest forecast?”
- “Which social signals support this trend?”
- “Explain this color forecast.”
- “Summarize the current fashion trends.”

## 3. Planned features

### 3.1 Database-grounded answers

The assistant should retrieve current information from the project database, including:

- Latest color trends
- Model forecasts
- Forecast probability and predicted labels
- Social-signal strength
- Mention counts
- Average sentiment
- Trend results by color, season, or year

### 3.2 Forecast explanations

For a selected color or forecast, the assistant should summarize the available supporting evidence, such as:

- Social signals
- Editorial signals
- Computer-vision color results
- Historical or engineered trend features
- Model probability or confidence values, when available

The explanation must distinguish between observed data and interpretation.

### 3.3 Suggested questions

The Home page may display predefined prompt buttons so users can explore the system without knowing the database structure.

### 3.4 Dashboard navigation

Responses may include links or buttons to relevant pages:

- Trends
- Trend Forecast
- Trends and Social Signals
- Library

### 3.5 Local reference-document support

The assistant may use approved documents stored under `docs/reference/` to explain system design and methodology. Examples include:

- Database architecture
- Data-source specifications
- Vogue ingestion methodology
- Twitter, Facebook, or Instagram technical details
- Color-lexicon and CIELAB methodology
- Model and deployment documentation

Reference documents are explanatory sources. Current metrics and forecasts should come from the live database whenever possible.

## 4. Source-of-truth rules

The assistant will use two distinct source categories:

| Source category | Intended use |
|---|---|
| PostgreSQL database | Current forecasts, trends, social signals, counts, probabilities, and other live project results |
| Approved local reference documents | System design, methodology, definitions, implementation notes, and historical documentation |

When the database and a reference document describe different time periods, the assistant should identify the difference rather than silently combining them.

If no appropriate database result or reference passage is available, the assistant should respond that the information is unavailable.

## 5. Proposed code organization

The feature should be separated from the page layout so that the Home page does not contain all database, document, and assistant logic.

```text
landing_page.py              # Streamlit chat interface and session state
assistant_service.py         # Question handling and response orchestration
assistant_queries.py         # Database queries for trends and forecasts
document_loader.py           # Text extraction from approved local documents
document_index.py            # Search or retrieval of reference content
ai_client.py                 # Optional external model integration
db.py                        # Existing database connection and data access
docs/reference/              # Existing project reference documents
docs/assistant_sources.yaml  # Proposed approved-source manifest
```

The initial implementation may use deterministic question routing and database queries. An external AI model can be added later without changing the Streamlit interface substantially.

## 6. Proposed functions

The following functions describe the intended responsibilities. Names may change during implementation.

```text
get_top_trending_colors(limit=10)
get_latest_forecasts(season=None, year=None)
get_social_signal_summary(color_name=None)
explain_forecast(color_name, season=None, year=None)
search_reference_documents(question)
answer_user_question(question)
```

Each implemented function should include a Python docstring describing its purpose, parameters, return value, data sources, and possible errors.

## 7. Conversation behavior

The assistant should:

- Preserve conversation messages during the current Streamlit session
- Use a clear, concise response format
- Present values with their units and time period
- Name the relevant color, season, year, or run when applicable
- Identify whether the answer came from database data or local documentation
- Avoid inventing data, citations, forecasts, or database records
- Explain when a requested filter has no matching records

The first version does not need long-term memory or user-specific profiles.

## 8. Local reference-document management

The existing files in `docs/reference/` should remain the source documents. The assistant feature should add metadata around those files rather than modifying them automatically.

The proposed `docs/assistant_sources.yaml` manifest may record:

```yaml
- path: docs/reference/2.G. Tech Details_Color Lexicon v1.0.docx
  category: color_lexicon
  version: "1.0"
  approved: true
  indexed: false
```

The document-processing workflow should record, where practical:

- File path
- Document title
- Category
- Version or document date
- File modification date
- File hash
- Indexing status

This will allow the system to detect changed documents and re-index only approved files that have been updated.

## 9. Security and reliability requirements

- Database credentials must remain in environment variables and must not be placed in prompts or source code.
- The assistant should use read-only database queries.
- SQL should use parameterized values.
- Only approved local reference documents should be searchable.
- Errors from the database or document reader should be displayed in user-friendly language.
- The assistant should not expose secrets, connection strings, or raw database errors to end users.

## 10. Implementation phases

### Phase 1 — Interface prototype

**Target reference date:** November 2026  
Add the chat dialog, session history, welcome message, and suggested prompts to the Home section. Responses may initially be placeholders or deterministic examples.

### Phase 2 — Database-grounded responses

**Target reference date:** November–December 2026  
Connect the assistant to read-only queries for trends, forecasts, and social signals. Add response validation and no-data handling.

### Phase 3 — Reference-document retrieval

**Target reference date:** December 2026  
Add approved-source metadata, document text extraction, search, and source identification for methodology questions.

### Phase 4 — Optional AI interpretation

**Target reference date:** Future enhancement  
Add an external AI model only if needed for flexible natural-language interpretation. Retrieved database results and approved document passages should be supplied as context.

## 11. Testing requirements

Testing should cover:

- Empty questions
- Common suggested prompts
- Questions with no matching database records
- Invalid color, season, or year filters
- Database connection failures
- Missing or unreadable reference documents
- Responses that mix live data and documentation
- Session history behavior after page reruns

The assistant should be tested with known database results so that answers can be compared against expected values.

## 12. Revision trail

### November 12, 2026 — Version 0.1

- Created the initial feature specification.
- Defined Option 2 as a functional assistant connected to project data.
- Added planned support for approved local reference documents.
- Defined proposed code organization and function responsibilities.
- Established database and reference-document source-of-truth rules.
- No application code changes were made as part of this specification.

## 13. Open decisions

The following decisions should be made before implementation:

- Whether the first release will use deterministic routing only or an external AI model
- Which database tables and queries are approved for assistant responses
- Which documents under `docs/reference/` are approved sources
- Whether responses should display citations or document names
- Whether navigation buttons should be included in the first release
