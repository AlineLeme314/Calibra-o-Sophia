import streamlit as st
import pandas as pd
from src.crawler import NewsCrawler
from src.extractor import EntityExtractor
from src.sentiment import SentimentAnalyzer
from src.cache import Database
from src.correlation import CorrelationEngine

# Page config
st.set_page_config(
    page_title="OSINT Intelligence Dashboard",
    page_icon="🕵️",
    layout="wide"
)

# Initialize components
@st.cache_resource
def init_db():
    return Database()

db = init_db()
crawler = NewsCrawler()
extractor = EntityExtractor()
sentiment_analyzer = SentimentAnalyzer()
correlation_engine = CorrelationEngine(db)

# Sidebar
st.sidebar.title("🕵️ OSINT Control")
rss_url = st.sidebar.text_input("RSS Feed URL", "https://g1.globo.com/rss/g1/")
if st.sidebar.button("Fetch and Process"):
    with st.spinner("Crawling and analyzing..."):
        articles = crawler.fetch_feed(rss_url)
        for article in articles:
            # Analyze sentiment
            score, label = sentiment_analyzer.analyze(article['content'])
            article['sentiment_score'] = score
            article['sentiment_label'] = label

            # Extract entities
            entities = extractor.extract_all(article['content'])

            # Save to cache
            db.save_article(article, entities)
        st.sidebar.success(f"Processed {len(articles)} articles!")

# Main content
st.title("Intelligence Dashboard")

tabs = st.tabs(["Articles", "Entities", "Correlations"])

with tabs[0]:
    st.header("Processed News Articles")
    articles_data = db.get_articles()
    if articles_data:
        df_articles = pd.DataFrame(articles_data)
        st.dataframe(df_articles[['title', 'published', 'sentiment_label', 'sentiment_score', 'link']], use_container_width=True)

        selected_article_title = st.selectbox("View details for article:", df_articles['title'].tolist())
        if selected_article_title:
            article = next(a for a in articles_data if a['title'] == selected_article_title)
            st.subheader(article['title'])
            st.write(f"**Date:** {article['published']}")
            st.write(f"**Sentiment:** {article['sentiment_label']} ({article['sentiment_score']:.2f})")
            st.write("**Summary:**")
            st.write(article['summary'])

            entities = db.get_entities_for_article(article['id'])
            if entities:
                st.write("**Extracted Entities:**")
                st.table(pd.DataFrame(entities))
    else:
        st.info("No articles in cache yet. Use the sidebar to fetch some!")

with tabs[1]:
    st.header("Extracted Entities")
    entities_data = db.get_all_entities()
    if entities_data:
        df_entities = pd.DataFrame(entities_data)
        # Count occurrences of each entity
        entity_counts = df_entities.groupby(['entity_type', 'entity_value']).size().reset_index(name='count')
        st.dataframe(entity_counts.sort_values(by='count', ascending=False), use_container_width=True)
    else:
        st.info("No entities found yet.")

with tabs[2]:
    st.header("Entity Correlations")
    correlated_groups = correlation_engine.get_correlated_articles()
    if correlated_groups:
        for group in correlated_groups:
            with st.expander(f"Entity: {group['entity']} (found in {len(group['articles'])} articles)"):
                for art in group['articles']:
                    st.write(f"- [{art['title']}]({art['link']}) ({art['published']})")
    else:
        st.info("No correlations found yet. Try fetching more data.")

# Footer
st.divider()
st.caption("OSINT Crawler & Analysis System - Built for Intelligence Analysis")
