from ddgs import DDGS
import arxiv

# TOOL 1: Accepts a custom query chosen by the AI Brain
def search_news(query: str) -> str:
    print(f"   🤖 [Tool Executing] Searching live news for: '{query}'")
    try:
        results = DDGS().news(query, max_results=3)
        news_list = []
        for item in results:
            news_list.append(
                f"Title: {item['title']}\n"
                f"Summary: {item['body']}\n"
                f"URL: {item['url']}\n"
            )
        return "\n---\n".join(news_list) if news_list else "No news found for this query."
    except Exception as e:
        return f"News search temporarily unavailable ({e}). Proceed with available data."

# TOOL 2: Polite, crash-proof arXiv search
def search_arxiv(query: str) -> str:
    print(f"   📄 [Tool Executing] Searching arXiv (cs.RO) for: '{query}'")
    try:
        # page_size=5 avoids downloading 100 items; delay_seconds=5.0 prevents HTTP 429!
        client = arxiv.Client(page_size=5, delay_seconds=5.0, num_retries=2)
        search = arxiv.Search(
            query=f"cat:cs.RO AND ({query})",
            max_results=3,
            sort_by=arxiv.SortCriterion.SubmittedDate
        )
        
        paper_list = []
        for paper in client.results(search):
            clean_abstract = paper.summary.replace("\n", " ")
            paper_list.append(
                f"Title: {paper.title}\n"
                f"Abstract: {clean_abstract}\n"
                f"URL: {paper.entry_id}\n"
            )
        return "\n---\n".join(paper_list) if paper_list else "No papers found for this query."
    except Exception as e:
        return f"arXiv temporarily rate-limited ({e}). Do not retry arXiv—compile the briefing using the news you already gathered."
