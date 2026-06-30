# FinSight Enterprise: Vietnamese Market Expansion & Ops Agent

FinSight Enterprise is a production-grade Agentic AI workflow engine designed specifically for B2B intelligence, operations automation, and expansion strategy in the Vietnamese market. 

Targeting enterprise teams in **Mobility, Real Estate, F&B, and Retail**, FinSight automates the highly manual process of cross-referencing competitor pricing, logistical density, and commercial leasing rates across localized platforms.

## The Enterprise Ops Problem

When an enterprise (e.g., a major F&B chain or retail franchisee) plans to open a new location in a specific district in Ho Chi Minh City or Hanoi, their expansion and strategy teams must conduct exhaustive market research. This involves manually pulling data from highly fragmented, localized platforms:

1. **Real Estate Leasing:** Extracting current commercial rental rates from platforms like **Batdongsan.com.vn** or **ChoTot**.
2. **Competitor F&B Pricing & Promotions:** Monitoring hyper-local pricing strategies on delivery platforms like **GrabFood** and **ShopeeFood**.
3. **Logistics & Mobility:** Assessing delivery radii and competitor density via local directories or **Traveloka**.

**The Technical Bottleneck**: 
Building traditional web scrapers (via BeautifulSoup or Python `requests`) for these platforms is virtually impossible today. They are built as Single Page Applications (SPAs) using React or Next.js, meaning data is heavily JavaScript-rendered on the client side. Furthermore, these platforms employ aggressive anti-bot protection. 

Maintaining a custom fleet of headless browsers (Puppeteer, Playwright) to bypass CAPTCHAs, wait for DOM hydration, and parse ever-changing HTML structures is an expensive, high-maintenance DevOps nightmare that destroys ROI.

---

## The TinyFish Differentiator

FinSight is built exclusively around the **TinyFish API suite**, utilizing it as the core engine for market discovery and extraction. It is the only architecture capable of scaling this workflow without massive infrastructure overhead.

### 1. Dynamic Market Discovery (TinyFish Search API)
Instead of hardcoding URLs that inevitably break, FinSight dynamically queries the live web. It uses the TinyFish Search API to discover real-time listings on Batdongsan or specific competitor storefront URLs on GrabFood based on natural language queries, ensuring absolute data freshness.

### 2. Headless JS Execution & Anti-Bot Bypass (TinyFish Fetch API)
TinyFish Fetch natively handles the complex headless browser rendering required to execute JavaScript on ShopeeFood and Batdongsan. It waits for dynamic rates to populate in the DOM and automatically handles standard anti-bot challenges.

### 3. Token-Efficient Extraction
LLMs have strict token limits. Feeding raw HTML from 5 different GrabFood pages into an LLM will immediately cause a context window overflow or severe hallucination. TinyFish Fetch automatically strips DOM clutter (headers, footers, ad trackers) and converts the payload into highly token-efficient **Markdown**. This allows FinSight to feed massive amounts of competitor data into an LLM simultaneously for accurate synthesis.

---

## Design & UI Architecture

FinSight Enterprise features a bespoke, premium React/Tailwind frontend designed to bridge the gap between physical market presence and digital intelligence.

### 1. Dynamic Vietnamese Skylines
The UI features custom-crafted SVG skylines highlighting iconic architecture in Vietnam.
- **Ho Chi Minh City (HCMC):** Features the Bitexco Financial Tower with its distinct helipad, the towering stepped profile of Landmark 81, and a dense cluster of modern corporate towers.
- **Hanoi:** Features the Lotte Center, the Keangnam Hanoi Landmark Tower, traditional pagoda-style rooftops, and distinct modern silhouettes.

### 2. 40-Second Sky & Celestial Cycle
The hero section is powered by a continuous, 10-phase CSS animation cycle that transitions the atmosphere every 40 seconds:
- Blazing golden dawn → brilliant midday blue → golden hour amber → fiery crimson dusk → deep purple twilight → midnight navy black.
- Features a synchronized celestial orb (Sun to Moon) and a dynamic star field that only phases in during the night cycle.

### 3. The "Physical to Digital" Transition Matrix
Bridging the physical skyline and the data dashboard is a unique, animated transition zone:
- **Reflected Skyline:** The physical city silhouette reflects upside-down into a digital void.
- **Perspective 3D Data Grid:** A golden tech-grid is rendered with a 75-degree 3D perspective transform, symbolizing the entry into the intelligence matrix.
- **Data Flow:** Features a central glowing transmission beam and animated, floating CSS data particles that rise upward into the physical layer.

### 4. Enterprise Intelligence Dashboard
- **Live Market Ticker:** A continuous, seamless ticker tracking live Vietnamese bank rates (VPBank, Techcombank, BIDV, etc.) and commercial real estate rent indexes.
- **Query Matrix:** A structured, 3-column query interface tailored for Market Intel, SME Finance, and Regulatory Compliance.
- **Progressive Agent Status:** A 3-step dynamic status panel that visually tracks the TinyFish agent as it moves from Search → Fetch → Synthesize.

---

## Enterprise System Architecture

The backend is built on a serverless-ready **FastAPI** architecture, utilizing advanced concurrency control, exponential backoff strategies, and structured logging.

```mermaid
graph TD
    classDef client fill:#f9f,stroke:#333,stroke-width:2px;
    classDef core fill:#bbf,stroke:#333,stroke-width:2px;
    classDef external fill:#dfd,stroke:#333,stroke-width:2px;

    Client[Enterprise Dashboard]:::client -->|POST /api/v1/intelligence/query| API[FastAPI Gateway]:::core
    
    subgraph FinSight Backend Engine
        API --> Config[Pydantic Config Manager]
        API --> Cache{Async In-Memory Cache}
        
        Cache -- Cache Hit --> Client
        Cache -- Cache Miss --> Orchestrator[Agent Orchestrator]
        
        Orchestrator --> TF_Search[TinyFish Search Client]
        Orchestrator --> Semaphore{Asyncio Semaphore}
        Semaphore --> TF_Fetch[TinyFish Fetch Client]
        Orchestrator --> LLM[LLM Synthesis Client]
        
        TF_Search -.-> |Tenacity Retry| TF_Search
        TF_Fetch -.-> |Tenacity Retry| TF_Fetch
        LLM -.-> |Tenacity Retry| LLM
    end
    
    subgraph External Platforms
        TF_Search -->|api.search.tinyfish.ai| Web[Vietnamese Web]:::external
        TF_Fetch -->|api.fetch.tinyfish.ai| SPAs[GrabFood, ShopeeFood, Batdongsan]:::external
        LLM -->|gpt-4o / Claude 3.5| OpenAI[Enterprise LLM API]:::external
    end
```

---

## Execution Sequence

The following sequence diagram details how FinSight processes a complex operations query:
*(e.g., "Analyze commercial rental prices in District 1, HCMC on Batdongsan, and compare the current promotional strategies of major coffee chains on ShopeeFood.")*

```mermaid
sequenceDiagram
    autonumber
    participant OpsTeam as Expansion Team
    participant Gateway as FastAPI Route
    participant Agent as Workflow Orchestrator
    participant TF as TinyFish APIs
    participant OpenAI as LLM Engine

    OpsTeam->>Gateway: POST /query {"query": "...", "type": "expansion"}
    Gateway->>Agent: process_query(query)
    
    rect rgb(240, 248, 255)
        Note over Agent,TF: Phase 1: Dynamic B2B Discovery
        Agent->>TF: Search API ("Commercial rent D1 Batdongsan")
        TF-->>Agent: Returns List of URLs
    end

    rect rgb(245, 245, 245)
        Note over Agent,TF: Phase 2: Concurrent Headless Extraction
        Agent->>Agent: Apply Concurrency Limits (Max 3)
        par Fetch URL 1 (Batdongsan)
            Agent->>TF: Fetch API (format="markdown")
        and Fetch URL 2 (ShopeeFood - Coffee House)
            Agent->>TF: Fetch API (format="markdown")
        and Fetch URL 3 (ShopeeFood - Highlands)
            Agent->>TF: Fetch API (format="markdown")
        end
        TF-->>Agent: Aggregated Clean Markdown
    end

    rect rgb(250, 240, 245)
        Note over Agent,OpenAI: Phase 3: Intelligence Synthesis
        Agent->>OpenAI: Synthesize (Markdown Context + Original Query)
        OpenAI-->>Agent: Structured Expansion Report (JSON)
    end

    Agent->>Agent: Cache Result (TTL: 1 Hour)
    Agent->>Gateway: QueryResponse Object
    Gateway-->>OpsTeam: Synthesized Business Intelligence
```

---

## Concurrency & Resiliency Logic

To ensure enterprise-grade stability, FinSight employs several advanced backend patterns:

```mermaid
stateDiagram-v2
    [*] --> RequestReceived
    RequestReceived --> CacheCheck
    
    CacheCheck --> ReturnCachedResponse: Cache Hit
    ReturnCachedResponse --> [*]
    
    CacheCheck --> ExternalAPICalls: Cache Miss
    
    state ExternalAPICalls {
        [*] --> CallTinyFishSearch
        CallTinyFishSearch --> RetryBackoff: HTTP 429/502
        RetryBackoff --> CallTinyFishSearch
        CallTinyFishSearch --> AcquireSemaphore: Success
        
        AcquireSemaphore --> ConcurrentFetch
        ConcurrentFetch --> FetchRetry: HTTP 429/502
        FetchRetry --> ConcurrentFetch
        ConcurrentFetch --> ReleaseSemaphore: Markdown Extracted
        
        ReleaseSemaphore --> LLMSynthesis
    }
    
    ExternalAPICalls --> CacheSave: Synthesis Complete
    CacheSave --> ReturnFreshResponse
    ReturnFreshResponse --> [*]
```

---

## Technology Stack

* **Framework:** Python 3.10+ / FastAPI
* **Data Validation:** Pydantic (Strict typing and bounded length constraints)
* **Configuration:** Pydantic Settings (Startup validation of environment secrets)
* **Market Discovery & Extraction:** TinyFish API (Search & Fetch)
* **Intelligence Synthesis:** OpenAI API (GPT-4o)
* **Resiliency:** Tenacity (Exponential Backoff & Jitter for 429/502 handling)
* **Concurrency:** `asyncio.Semaphore` (Prevents upstream DDOS and memory leaks)
* **Observability:** Custom JSON Structured Logger (Ideal for Datadog / CloudWatch)
* **Deployment Target:** Vercel (Serverless Edge)

---

## Prerequisites & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-org/finsight-enterprise.git
   cd finsight-enterprise
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure Environment Variables:**
   Create a `.env` file in the root directory. The application will fail to start if these are missing.
   ```env
   TINYFISH_API_KEY=your_tinyfish_api_key_here
   OPENAI_API_KEY=your_openai_api_key_here
   # Optional configurations
   TIMEOUT_SECONDS=60
   MAX_CONCURRENT_FETCHES=3
   ```

## Usage & Local Development

Start the local Uvicorn development server:

```bash
uvicorn api.index:app --reload
```

Access the interactive API documentation (Swagger UI) at:
`http://127.0.0.1:8000/docs`

## API Documentation

### `POST /api/v1/intelligence/query`

Generates a comprehensive market intelligence report based on real-time data extraction.

**Request Body:**
```json
{
  "query": "Compare current leasing rates for 100sqm retail spaces in District 1 on Batdongsan with the promotional discounts currently offered by Highlands Coffee on ShopeeFood.",
  "query_type": "competitor"
}
```
*Valid `query_type` values: `sme_loan`, `regulatory`, `competitor`*

**Response Payload:**
```json
{
  "status": "success",
  "results": [
    {
      "title": "Analysis for: Compare current leasing rates...",
      "summary": "Based on real-time extraction from Batdongsan, average leasing rates for 100sqm in District 1 are currently... Meanwhile, on ShopeeFood, Highlands Coffee is running a 20% discount campaign...",
      "source_urls": [
        "https://batdongsan.com.vn/cho-thue-mat-bang-quan-1",
        "https://shopeefood.vn/ho-chi-minh/highlands-coffee"
      ],
      "confidence_score": 0.95
    }
  ],
  "analysis": "Synthesis complete. See summary for strategic details."
}
```

---

## Deployment (Vercel)

FinSight is designed for stateless, serverless deployment. 

1. Ensure the `vercel.json` file is present in the root directory.
2. Link your project via the Vercel CLI:
   ```bash
   vercel link
   ```
3. Set your production environment variables in the Vercel Dashboard.
4. Deploy:
   ```bash
   vercel --prod
   ```
