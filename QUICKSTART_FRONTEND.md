# QuickStart Guide - ResearchMate AI Frontend

## 🚀 Start the Application

### Step 1: Start Backend
Open a terminal and run:
```cmd
cd backend
.venv\Scripts\activate.bat
python main.py
```
✅ Backend runs on: **http://localhost:8000**

### Step 2: Start Frontend
Open another terminal and run:
```cmd
cd frontend
npm run dev
```
✅ Frontend runs on: **http://localhost:5173**

### Step 3: Open Browser
Navigate to: **http://localhost:5173**

---

## 📚 Using the Library Page

### Upload Documents
1. Click the **Library** tab in navigation
2. Drag a file into the upload zone (or click to browse)
3. Supported formats: PDF, TXT, MD
4. Wait for processing (text extraction → chunking → embedding generation)
5. Document appears in the list with ✅ Ready status

### View Document Details
1. Find your document in the list
2. Click **View Details** button
3. See extraction summary (characters, pages, words)
4. See chunk statistics (total chunks, average size)
5. Browse through all chunks with pagination
6. Each chunk shows:
   - Content
   - Source page/section
   - Character count
   - Embedding status ✨

### Delete Documents
1. Click **Delete** button on any document
2. Confirm deletion in the modal
3. Document and all chunks/embeddings are removed

---

## 🔍 Using the Explore Page

### Tab 1: Model Info
- View embedding model details
- Check model status (should show ✅ Ready)
- See embedding dimensions (384)
- Understand what embeddings are

### Tab 2: Text Inspector
1. Enter any text in the input box
2. Click **Generate Embedding** (or Ctrl+Enter)
3. See the 384-dimensional vector
4. View statistics (norm, min, max, mean, std)
5. Understand vector properties

**Try these:**
- "Neural networks learn from data"
- "Machine learning uses algorithms"
- "Chocolate chip cookie recipe"

### Tab 3: Similarity Calculator
1. Enter two texts to compare
2. Click **Calculate Similarity**
3. See similarity score (-1 to 1)
4. View visual similarity bar
5. Read automatic interpretation

**Try these pairs:**
- Similar: "cat" and "feline"
- Different: "cat" and "computer"
- Related: "AI" and "machine learning"

### Tab 4: Similarity Experiment
1. Click **Load Example** for pre-filled texts
2. Or enter your own:
   - Two texts that are related (similar topics)
   - One text that is unrelated (different topic)
3. Click **Run Experiment**
4. See pairwise similarities:
   - Related 1 ↔ Related 2 (HIGH similarity)
   - Related 1 ↔ Unrelated (LOW similarity)
   - Related 2 ↔ Unrelated (LOW similarity)
5. Read the analysis and learning notes

**This demonstrates how semantic search works!**

---

## ✅ What to Test

### Basic Functionality
- [ ] Upload a PDF document
- [ ] Upload a TXT document
- [ ] View document list
- [ ] Open document details
- [ ] Navigate through chunks
- [ ] Delete a document
- [ ] Generate text embedding
- [ ] Calculate similarity between texts
- [ ] Run similarity experiment

### Expected Behavior
- ✅ Documents process automatically after upload
- ✅ Chunks are created with embeddings
- ✅ Similar texts have HIGH similarity scores (>0.7)
- ✅ Different texts have LOW similarity scores (<0.3)
- ✅ Embedding vectors are 384 dimensions
- ✅ Vector norm is close to 1.0 (normalized)

---

## 🎯 Sample Test Scenario

### Scenario: Upload and Explore a Document

1. **Upload**
   - Go to Library page
   - Drag `sample_files/research/neural_networks_overfitting.txt`
   - Wait for ✅ Ready status

2. **Inspect**
   - Click **View Details**
   - Note the chunk count (should be 10-20 chunks)
   - Check extraction metadata
   - Browse through chunks
   - Verify ✨ Embedded status on chunks

3. **Experiment**
   - Go to Explore page → Text Inspector
   - Copy first paragraph from your document
   - Generate its embedding
   - See the 384-dimensional vector

4. **Compare**
   - Go to Similarity Calculator
   - Text 1: "Neural networks can overfit training data"
   - Text 2: "Machine learning models memorize training examples"
   - Calculate similarity (should be HIGH, >0.7)

5. **Verify**
   - Go back to Library
   - Delete the test document
   - Confirm deletion
   - Verify document is removed

---

## 🐛 Troubleshooting

### Backend not connecting
- Check backend terminal: should show "Uvicorn running on http://0.0.0.0:8000"
- Verify no errors in backend logs
- Test: http://localhost:8000/api/health (should return JSON)

### Frontend not loading
- Check frontend terminal: should show "Local: http://localhost:5173"
- Clear browser cache (Ctrl+Shift+R)
- Check browser console for errors (F12)

### Upload fails
- Check file format (PDF, TXT, MD only)
- Check file size (should be reasonable, <50MB)
- Check backend logs for extraction errors
- Verify PyMuPDF installed for PDF support

### Embeddings not generating
- Check backend logs for model loading errors
- Verify sentence-transformers installed
- Verify torch 2.4.1 installed (not 2.1.2)
- Test: http://localhost:8000/api/embeddings/info

---

## 📊 Expected Performance

### Document Processing Time
- **Small text file (10KB)**: 1-2 seconds
- **Medium PDF (100KB)**: 3-5 seconds
- **Large PDF (1MB)**: 10-20 seconds

### Embedding Generation
- **Single text**: <1 second
- **10 chunks**: 1-2 seconds
- **50 chunks**: 5-10 seconds

*Times vary based on CPU speed*

---

## 🎓 Learning Objectives Achieved

After using the application, you should understand:

1. **Document Processing**
   - How text is extracted from PDFs and text files
   - Why we split documents into chunks
   - What metadata is preserved

2. **Text Embeddings**
   - What embeddings are (numerical representations)
   - How they capture semantic meaning
   - Why they're 384 dimensions
   - What normalized vectors mean

3. **Semantic Similarity**
   - How cosine similarity works
   - What different scores mean
   - Why similar texts have higher scores
   - How this enables semantic search

4. **Vector Search Foundation**
   - How documents become searchable
   - Why semantic search differs from keyword search
   - How retrieval systems work

---

## 🎉 You're Ready!

Your ResearchMate AI application is now fully functional for Stages 1-3. You can:

- ✅ Upload and manage research documents
- ✅ View document processing details
- ✅ Inspect text chunks and embeddings
- ✅ Experiment with semantic similarity
- ✅ Learn how AI document processing works

**Have fun exploring!** 🚀

---

## 📞 Need Help?

- Check backend logs in the terminal
- Check browser console (F12) for frontend errors
- Review `FRONTEND_IMPLEMENTATION_COMPLETE.md` for detailed docs
- Review `STAGE3_SUMMARY.md` for backend details
