from app.data_sources.pubmed import PubMedClient


SAMPLE_XML = """
<PubmedArticleSet>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>123</PMID>
      <Article>
        <ArticleTitle>Example peptide paper</ArticleTitle>
        <Abstract><AbstractText Label="BACKGROUND">Useful abstract text.</AbstractText></Abstract>
      </Article>
    </MedlineCitation>
  </PubmedArticle>
</PubmedArticleSet>
"""


def test_pubmed_xml_parser():
    docs = PubMedClient("test@example.com")._parse_xml(SAMPLE_XML, "bpc-157")
    assert len(docs) == 1
    assert docs[0].external_id == "123"
    assert "Useful abstract text" in docs[0].text
