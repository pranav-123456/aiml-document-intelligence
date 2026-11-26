function Study() {
  return (
    <div>
      <h1 className="page-title">Study</h1>
      <div className="empty-state">
        <div className="empty-state-icon">🎓</div>
        <h2>Study Features Coming Soon</h2>
        <p>
          The AI-powered study features are not yet implemented. In future stages, you'll be able to:
        </p>
        <ul style={{ textAlign: 'left', maxWidth: '500px', margin: '1rem auto', lineHeight: 1.8 }}>
          <li>Ask questions about your documents (RAG-based Q&A)</li>
          <li>Get answers with citations showing source passages</li>
          <li>Generate summaries of documents or sections</li>
          <li>Create quizzes to test your understanding</li>
          <li>Evaluate answer quality and citation accuracy</li>
        </ul>
        <p style={{ marginTop: '1.5rem', fontSize: '0.9rem', fontStyle: 'italic' }}>
          <strong>Implementation Plan:</strong><br />
          Stage 5: RAG question answering with citations<br />
          Stage 7: Summaries and quiz generation<br />
          Stage 8: Evaluation and metrics
        </p>
      </div>
    </div>
  );
}

export default Study;
