PrepAI
A Streamlit study assistant for Google Cloud Run. Upload a PDF, ask questions about it, and review the pages used to answer. You can also generate practice questions, prepare for interviews, and export presentations and résumés.

Deploy · Use Llama · Project files · Run locally · Troubleshooting
How it works
PrepAI extracts text from each PDF page, splits it into overlapping passages, and uses the bundled MiniLM model to index them. For each question, it retrieves up to five passages and sends them with the question to the configured AI provider. The dashboard shows recent activity, and History stores past conversations.
Workspace	What you can do
Summary	Turn a text-based PDF into revision notes
Q&A Assistant	Ask questions with page references or generate MCQs, short answers and long answers
Interview Prep	Generate role-specific questions and sample answers from a résumé or job description
Aptitude	Practise a topic with worked solutions
PPT and Resume	Download editable PowerPoint and Word files
History	Reopen saved conversations after signing in
Deploy to Google Cloud Run
Before you start, choose a dedicated, billing-enabled Google Cloud project. Copy its project ID. Your account needs permission to enable APIs, configure IAM, create service accounts and secrets, and deploy Firestore and Cloud Run.

Have your Ollama API key or your chosen provider’s key ready. Enter it only at the hidden prompt.
1. Open the project
Upload the archive to your home directory in Google Cloud Shell and run these commands in Bash.
cd ~
unzip PrepAI_Cloud_Run_EN.zip
cd PrepAI_Cloud_Run_EN
If you cloned the repository from GitHub, open the directory containing app.py and deploy.sh and continue below.
2. Choose a model provider
Replace YOUR_PROJECT_ID with the Google Cloud project ID. Run one of the following commands.

Ollama Cloud uses gemma4:31b by default. Check the hosted model list before selecting a different model.
bash deploy.sh YOUR_PROJECT_ID
Llama on a hosted Ollama server requires an HTTPS endpoint that Cloud Run can reach. Replace the example host and model ID with values supported by your server. Use a gateway that validates bearer tokens.
OLLAMA_BASE_URL='https://your-server.example' OLLAMA_MODEL='llama3.2:3b' bash deploy.sh YOUR_PROJECT_ID
Llama through an OpenAI-compatible provider requires a chat completions endpoint and the provider’s own API key.
AI_PROTOCOL=openai OLLAMA_BASE_URL='https://your-provider.example/v1' OLLAMA_MODEL='your-llama-model-id' bash deploy.sh YOUR_PROJECT_ID
Use the exact API model ID without the ollama run prefix. The client appends the endpoint path. Leave /chat and /chat/completions out of the base URL. A laptop’s localhost address is inaccessible from Cloud Run.
3. Confirm and verify
1. Review the project ID, region and provider URL. Type DEPLOY to proceed.
2. Paste the API key for the displayed host. Choose a separate signup invite code of at least 12 characters. Both prompts hide your input.
3. Open the PrepAI URL printed by the script. If migrating existing accounts, complete the import below before registering the same email addresses.
4. Select Sign Up, enter the invite code, and create an account. Log in and select Dashboard → Test AI connection. This sends a small request to your provider.
5. Open Summary, upload a PDF, and select Build knowledge base. Ask a question in Q&A Assistant and verify its page reference.
The deployment creates a public login page with invite-only registration. Keep the invite code private. The setup is intended for a small, trusted group. For wider access, add email verification, rate limits and per-user quotas.

Configuration
Setting	Default	Purpose
OLLAMA_BASE_URL	https://ollama.com	Trusted model provider
OLLAMA_MODEL	gemma4:31b	Model ID shared by all generation tools
AI_PROTOCOL	ollama	Choose ollama or openai
AI_TIMEOUT_SECONDS	180	Model response timeout, from 10 to 600 seconds
OLLAMA_API_KEY	Secret Manager	Provider credential
SIGNUP_CODE	Secret Manager	Invitation code for new accounts
REGION	asia-south2	Deployment region, Delhi
To change models with the same provider, edit OLLAMA_MODEL in Cloud Run → prepai → Edit & deploy new revision → Variables & Secrets. When switching providers, update the base URL, protocol and key together.

The script creates separate build and runtime identities. It grants the runtime identity Firestore access across the project. Each deployment creates new secret versions. Keep versions used by active revisions.

The service starts with 1 CPU, 1 GiB of memory, concurrency 8, session affinity, a 3,600-second request timeout and a configured range of 0–1 instances. Choose a region before creating the default Firestore database. An existing Native database retains its location. Builds, images, open sessions, database operations, secrets and model calls can incur charges. Configure billing alerts.
Data and privacy
Data	Storage and handling
Accounts, password hashes, activity, filenames and Q&A history	Firestore on Cloud Run, SQLite during local development
Uploaded PDFs, search indexes and generated drafts	Current Streamlit session. Download drafts before leaving and re-upload PDFs after a session reset
Questions, document excerpts, summary text and résumé details	Sent to the selected model provider when needed. Remove sensitive information before submitting
API key and invitation code	Stored as versioned secrets in Google Cloud
PDF limits are 20 MB, 300 pages and 400,000 extracted characters per file. Run OCR on scanned pages first. Large summaries or question sets may use multiple model requests. When reopening a conversation, check the active PDF before asking another question.
Project files
Path	Responsibility
app.py	Authentication, navigation, dashboard and study workflows
assets/style.css, .streamlit/config.toml	Styling, theme and upload settings
utils/ai_client.py	Provider configuration, authentication, requests and error messages
utils/pdf_loader.py, utils/chunker.py	PDF extraction and page-aware text splitting
utils/embeddings.py, utils/vector_store.py, utils/rag_pipeline.py	Semantic search and document-based answers
utils/cloud_db.py, utils/local_db.py, utils/passwords.py	Account storage, chat history and password verification
utils/prep_tools.py, utils/summarizer.py, utils/question_generator.py	Study tools, document exports and question generation
model/	MiniLM model, tokenizer, attribution and license
Dockerfile, start.sh, deploy.sh	Container build, server startup and Cloud Run deployment
migrate.py, tests/	Optional data import and automated checks
Local development on Windows
Open PowerShell in the project directory. Install Python 3.12, then create the environment.
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt
For local Ollama, start the server and make sure the selected model is installed.
$env:OLLAMA_BASE_URL="http://localhost:11434"
$env:OLLAMA_MODEL="llama3.2:3b"
.\\.venv\\Scripts\\python.exe -m streamlit run app.py
Import existing accounts
Back up your original users.db and close the old application. Use the environment above with the Google Cloud CLI installed. Replace the example path and project ID. The first migration command previews record counts without writing data.
gcloud auth application-default login
.\\.venv\\Scripts\\python.exe migrate.py "D:\\PrepAI\\users.db"
After checking the counts, run the import once.
.\\.venv\\Scripts\\python.exe migrate.py "D:\\PrepAI\\users.db" --project YOUR_PROJECT_ID --apply
The importer reads the source database in read-only mode, skips existing email addresses and supports up to 450 records per account. Sign in with the original credentials and confirm that history appears. Keep the database out of Git and deployment archives.
Testing
.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -v
The Firestore integration test requires a local emulator and skips automatically when one is unavailable. The application passed 10 automated tests with the emulator. Browser checks used a simulated AI endpoint. Confirm live provider access after deployment.
Troubleshooting
Symptom	First check
Cloud deployment fails	Verify billing, project ID, IAM permissions and organization policy for public access
Login fails with a database error	Check the default Firestore Native database and the runtime account’s roles/datastore.user role
HTTP 401 or 403	Check the provider key and account access to the selected model
HTTP 400 or 404	Check the model ID, protocol, base URL and input length
HTTP 429 or timeout	Review provider quota and try a shorter prompt or a smaller document
Website opens but AI fails	Run Test AI connection. The health endpoint checks the web server only
The PDF disappears after reconnecting	Upload it again and rebuild the index. Saved conversations remain in History
License
The application uses the MIT license. See LICENSE for terms and model/NOTICE and model/LICENSE for the bundled model.

Ollama Cloud · Cloud Run deployments · Secret Manager
