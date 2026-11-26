import { useState } from 'react';
import ModelInfo from '../components/ModelInfo';
import EmbeddingInspector from '../components/EmbeddingInspector';
import SimilarityCalculator from '../components/SimilarityCalculator';
import SimilarityExperiment from '../components/SimilarityExperiment';
import './Explore.css';

type Tab = 'model' | 'inspect' | 'similarity' | 'experiment';

function Explore() {
  const [activeTab, setActiveTab] = useState<Tab>('model');

  return (
    <div>
      <h1 className="page-title">Explore Embeddings</h1>
      
      <div className="explore-intro">
        <p>
          Explore how text embeddings work by inspecting vectors, calculating similarities,
          and running experiments. This is the foundation of semantic search!
        </p>
      </div>

      <div className="tabs-container">
        <div className="tabs">
          <button
            className={`tab ${activeTab === 'model' ? 'active' : ''}`}
            onClick={() => setActiveTab('model')}
          >
            🤖 Model Info
          </button>
          <button
            className={`tab ${activeTab === 'inspect' ? 'active' : ''}`}
            onClick={() => setActiveTab('inspect')}
          >
            🔍 Text Inspector
          </button>
          <button
            className={`tab ${activeTab === 'similarity' ? 'active' : ''}`}
            onClick={() => setActiveTab('similarity')}
          >
            ⚖️ Similarity
          </button>
          <button
            className={`tab ${activeTab === 'experiment' ? 'active' : ''}`}
            onClick={() => setActiveTab('experiment')}
          >
            🧪 Experiment
          </button>
        </div>

        <div className="tab-content">
          {activeTab === 'model' && <ModelInfo />}
          {activeTab === 'inspect' && <EmbeddingInspector />}
          {activeTab === 'similarity' && <SimilarityCalculator />}
          {activeTab === 'experiment' && <SimilarityExperiment />}
        </div>
      </div>
    </div>
  );
}

export default Explore;
