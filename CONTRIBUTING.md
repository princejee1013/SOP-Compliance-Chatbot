# Contributing to SOP Compliance Chatbot

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the code, not the person

## Getting Started

1. **Fork** the repository
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/yourusername/sop-compliance-chatbot.git
   cd sop-compliance-chatbot
   ```
3. **Create** a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Setup

```bash
# Create conda environment
conda create -n sop-dev python=3.10
conda activate sop-dev

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt  # If exists

# Run tests
pytest tests/ -v -s
```

## Coding Standards

### Python Style
- Follow **PEP 8** (max 100 chars per line)
- Use **type hints** for all functions
- Write **docstrings** for all public functions and classes
- Use **logging** instead of print statements

Example:
```python
def process_query(question: str, max_length: int = 500) -> Dict[str, Any]:
    """
    Process user query and retrieve relevant documents.
    
    Args:
        question: User's question
        max_length: Maximum question length
        
    Returns:
        Dictionary with answer and sources
        
    Raises:
        ValueError: If question is empty
    """
    logger.info(f"Processing query: {question[:50]}...")
    
    if not question or not question.strip():
        logger.error("Empty question provided")
        raise ValueError("Question cannot be empty")
    
    # ... implementation ...
    
    return response
```

### Documentation
- Add docstrings to all functions
- Update README if adding features
- Document new environment variables in `.env.example`
- Add comments for complex logic

### Testing
- Write tests for new features
- Run `pytest tests/ -v` before committing
- Aim for 80%+ code coverage
- Test both happy path and error cases

Example test:
```python
def test_document_processor_chunking():
    """Test that documents are chunked correctly."""
    processor = DocumentProcessor()
    # Test implementation
    assert len(chunks) > 0
    assert all(len(c.page_content) > 0 for c in chunks)
```

## Commit Guidelines

### Commit Messages
Use clear, descriptive commit messages:

```
feat: Add MMR retrieval algorithm
fix: Handle empty document chunks
docs: Update README with Azure setup
test: Add tests for RAG chain
refactor: Simplify embedding logic
```

Format:
```
<type>: <description>

<optional body>
<optional footer>
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `test`: Tests
- `refactor`: Code refactoring
- `perf`: Performance improvement
- `chore`: Build, dependencies, etc.

### Example Commits
```bash
git commit -m "feat: Add conversation memory to chatbot"
git commit -m "fix: Handle deployment not found errors gracefully"
git commit -m "docs: Add Azure OpenAI setup instructions"
```

## Pull Request Process

1. **Update** your local repo:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Push** to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

3. **Create** a Pull Request with:
   - Clear title describing the change
   - Description of what and why
   - Reference any related issues (#123)
   - Screenshots if UI changes
   - Test results

4. **Address** review feedback promptly

5. **Squash** commits if requested:
   ```bash
   git rebase -i HEAD~3  # Squash last 3 commits
   git push --force-with-lease
   ```

## Testing Before Submission

```bash
# Run all tests
pytest tests/ -v -s

# Run specific test
pytest tests/test_document_processor.py::test_chunking -v

# Check code style (if available)
black . --check
flake8 .
mypy .  # Type checking
```

## Reporting Issues

Use the issue tracker with:
- **Clear title**: "Bug: Chatbot crashes on empty query"
- **Description**: What happened and what you expected
- **Steps to reproduce**: Exact steps to recreate
- **Environment**: Python version, OS, dependencies
- **Error logs**: Full traceback or error message

## Feature Requests

Suggest enhancements with:
- **Clear title**: "Feature: Add export chat history to PDF"
- **Problem**: What problem does this solve?
- **Proposed solution**: How would it work?
- **Alternatives**: Other approaches considered
- **Additional context**: References, examples, etc.

## Documentation Improvements

Feel free to improve docs:
- Fix typos
- Add examples
- Clarify instructions
- Add troubleshooting tips

## Project Structure

When adding new features, consider:
- `app.py`: Streamlit UI components
- `src/config.py`: Configuration management
- `src/rag_chain.py`: LLM logic
- `src/utils.py`: Document processing
- `tests/`: Unit tests for new code

## Performance Considerations

When contributing, think about:
- API call costs (Azure OpenAI charges per token)
- Chunking strategy (affects retrieval quality)
- Caching (avoid redundant embeddings)
- Memory usage (embedding models are large)

## Security

- Never commit API keys or credentials
- Use `.env` for sensitive data
- Validate user inputs
- Handle errors gracefully
- Follow principle of least privilege

## Questions?

- Open a discussion issue
- Check existing issues and docs
- Review project README

Thank you for contributing! 🎉
