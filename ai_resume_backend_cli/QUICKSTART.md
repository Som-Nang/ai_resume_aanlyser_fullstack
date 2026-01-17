# ✅ Quick Setup Checklist

Complete these steps to get the Local AI Resume Analyzer running:

## Phase 1: Prerequisites (5 minutes)

- [ ] Python 3.8+ installed (`python --version`)
- [ ] pip package manager working (`pip --version`)
- [ ] Ollama downloaded from https://ollama.ai
- [ ] At least 8GB RAM available
- [ ] ~5GB free disk space

## Phase 2: Installation (5 minutes)

- [ ] Navigate to project: `cd /home/somnang/Desktop/ai_resume`
- [ ] Create virtual environment (optional):
  ```bash
  python -m venv venv
  source venv/bin/activate  # On Windows: venv\Scripts\activate
  ```
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Copy environment config: `cp .env.example .env`

## Phase 3: Ollama Setup (10 minutes)

- [ ] Start Ollama service:

  ```bash
  ollama serve
  ```

  (Keep this terminal open)

- [ ] In another terminal, pull a model:

  ```bash
  ollama pull llama3
  # or: ollama pull mistral
  ```

- [ ] Verify installation: `ollama list`

## Phase 4: Run Application (5 minutes)

Choose one method:

### Option A: Web API (Recommended)

- [ ] Start Flask server: `python app.py`
- [ ] Test endpoint:
  ```bash
  curl http://localhost:5000/api/health
  ```
- [ ] Expected response: `{"status":"healthy",...}`

### Option B: Command Line

- [ ] Run CLI:
  ```bash
  python cli.py \
    --resume sample-resume.pdf \
    --job sample_job_description.txt \
    --company "TechCorp" \
    --title "Engineer"
  ```

### Option C: Python Script

- [ ] Run examples: `python examples.py`
- [ ] Check output for successful completion

## Phase 5: First Analysis (5 minutes)

### Using Web API

```bash
# In a new terminal (while app.py is running):
curl -X POST http://localhost:5000/api/analyze \
  -F "resume=@your_resume.pdf" \
  -F "job_description=$(cat sample_job_description.txt)" \
  -F "company_name=TechCorp" \
  -F "job_title=Senior Engineer"
```

### Using CLI

```bash
python cli.py \
  --resume your_resume.pdf \
  --job sample_job_description.txt \
  --company "TechCorp" \
  --title "Senior Engineer" \
  --output results.json
```

## Phase 6: Verify Results

- [ ] Received JSON response
- [ ] ATS score between 0-100
- [ ] Missing keywords list populated
- [ ] Suggestions are actionable
- [ ] No errors in output

## Phase 7: Next Steps

### Immediate

- [ ] Read [README.md](README.md) for overview
- [ ] Review [SETUP_GUIDE.md](docs/SETUP_GUIDE.md) for detailed guide
- [ ] Test with your own resume

### Short Term

- [ ] Customize `.env` settings (model, file size, etc.)
- [ ] Explore [API.md](docs/API.md) for all endpoints
- [ ] Review code in `src/` directory

### Medium Term

- [ ] Read [SYSTEM_DESIGN.md](docs/SYSTEM_DESIGN.md) for architecture
- [ ] Modify analysis prompts in `resume_analyzer.py`
- [ ] Run tests: `python tests/test_analyzer.py`

### Long Term

- [ ] Build web UI (React/Vue)
- [ ] Integrate with job application workflow
- [ ] Batch process multiple resumes
- [ ] Deploy to production

---

## 🆘 Troubleshooting Quick Fixes

### Issue: "Ollama command not found"

```bash
# Install Ollama: https://ollama.ai
# Then verify: ollama --version
```

### Issue: "Model not found"

```bash
# Start Ollama service
ollama serve

# In another terminal
ollama pull llama3
```

### Issue: "Port 5000 already in use"

```bash
# Use different port
python app.py --port 5001

# Or kill existing process
lsof -ti:5000 | xargs kill -9
```

### Issue: "Permission denied on PDF"

```bash
# Fix file permissions
chmod 644 your_resume.pdf
```

### Issue: "Slow performance"

```bash
# Use faster model
OLLAMA_MODEL=mistral python app.py

# Or check system resources
free -h  # Linux
```

---

## ✨ Success Indicators

Once complete, you should see:

✅ Ollama service running and responding
✅ Model downloaded and available (`ollama list`)
✅ Flask API running at http://localhost:5000
✅ Health check returning `{"status":"healthy"}`
✅ First resume analysis completing in 20-40 seconds
✅ JSON response with ATS score and recommendations

---

## 📚 Documentation Map

| Document             | Purpose                 | Time   |
| -------------------- | ----------------------- | ------ |
| **START_HERE.md**    | This file - quick setup | 5 min  |
| **README.md**        | Project overview        | 10 min |
| **SETUP_GUIDE.md**   | Detailed installation   | 30 min |
| **ARCHITECTURE.md**  | Component design        | 20 min |
| **SYSTEM_DESIGN.md** | Full technical spec     | 45 min |
| **API.md**           | REST API reference      | 20 min |

---

## 🎯 Quick Command Reference

```bash
# Environment setup
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Ollama
ollama serve              # Start Ollama
ollama pull llama3       # Download model
ollama list              # Check models

# Run application
python app.py            # Flask API
python cli.py --help    # CLI tool
python examples.py      # Examples

# Testing
python tests/test_analyzer.py  # Run tests
python -m pytest tests/        # Pytest

# Configuration
cp .env.example .env    # Create config
export OLLAMA_MODEL=mistral  # Change model
```

---

## 📞 Getting Help

1. **Check Docs**: All solutions in START_HERE.md, SETUP_GUIDE.md, or API.md
2. **Review Examples**: See `examples.py` for usage patterns
3. **Run Tests**: `python tests/test_analyzer.py`
4. **Check Logs**: Monitor console output for errors
5. **Verify Ollama**: `ollama list` should show your model

---

## ✅ Final Verification

Run this to ensure everything is working:

```bash
# Check Python
python --version
# Expected: Python 3.8+

# Check Ollama
ollama list
# Expected: llama3 or mistral in list

# Check dependencies
python -c "import flask; import pdfplumber; print('✓ All dependencies installed')"

# Test API
curl http://localhost:5000/api/health
# Expected: {"status":"healthy",...}

# Run one analysis
python cli.py --resume your_resume.pdf --job "Senior Engineer role" \
  --company "Company" --title "Title"
# Expected: ATS score and analysis output
```

---

**Congratulations! You're ready to analyze resumes locally! 🚀**

Start with `python app.py` and visit the documentation for next steps.
