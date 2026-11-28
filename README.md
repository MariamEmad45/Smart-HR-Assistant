# Smart HR Assistant | RAG-Based HR System



An intelligent Human Resources assistant that combines employee self-service features, structured HR data management, and Retrieval-Augmented Generation (RAG) to answer questions about company policies.



## Project Overview



Smart HR Assistant is an AI-powered HR application designed to help employees access their personal HR information, manage leave requests, and ask questions about company policies through a conversational interface.



The system combines a relational database with a document-based retrieval system to provide context-aware HR assistance.



## Key Features



- **Employee Authentication:** Secure login using employee accounts.

- **Employee Dashboard:** Personalized employee overview.

- **Employee Profile:** Access to personal and employment information.

- **Work Arrangements:** View remote and office work arrangements.

- **Leave Management:** View leave balances and submit leave requests.

- **Leave Validation:** Validate leave dates, requested days, available balances, and overlapping requests.

- **Employee Data Privacy:** Restrict employees to accessing their own employee records.

- **AI HR Policy Assistant:** Ask natural-language questions about HR policies.

- **RAG Pipeline:** Retrieve relevant policy documents to support AI-generated answers.

- **Source-Based Answers:** Provide answers grounded in available HR policy documents.



## Technologies Used



- Python

- Streamlit

- SQLite

- Pandas

- LangChain

- ChromaDB

- Sentence Transformers

- Hugging Face Embeddings

- Ollama

- Llama 3.2 (1B)



## System Architecture



### 1. Structured Employee Data



SQLite is used to store and manage:



- Employee records

- Work arrangements

- Leave types

- Leave balances

- Leave requests

- User authentication records



### 2. HR Policy RAG System



The RAG pipeline consists of:



1\. Loading HR policy PDF documents.

2\. Extracting and splitting document text into chunks.

3\. Generating embeddings using Sentence Transformers.

4\. Storing document embeddings in ChromaDB.

5\. Retrieving relevant policy chunks using MMR search.

6\. Generating context-based answers using the local Ollama model.



### RAG Configuration



- **Embedding Model:** `sentence-transformers/all-MiniLM-L6-v2`

- **Vector Database:** ChromaDB

- **Collection Name:** `hr_policy_documents`

- **Chunk Size:** 800

- **Chunk Overlap:** 120

- **Retrieval Strategy:** Maximum Marginal Relevance (MMR)

- **LLM:** `llama3.2:1b`



## Project Structure



```text

Smart-HR-Assistant/

â”‚

â”œâ”€â”€ app.py

â”œâ”€â”€ requirements.txt

â”œâ”€â”€ README.md

â”œâ”€â”€ .gitignore

â”‚

â”œâ”€â”€ Analysis/

â”‚

â”œâ”€â”€ data/

â”‚   â”œâ”€â”€ employees.csv

â”‚   â”œâ”€â”€ employees_with_work_mode.xlsx

â”‚   â”œâ”€â”€ employees_with_work_mode_Dashboard.xlsx

â”‚   â””â”€â”€ policies/

â”‚       â”œâ”€â”€ code_of_conduct.pdf

â”‚       â”œâ”€â”€ hardware_stipends.pdf

â”‚       â”œâ”€â”€ Leave_Policy.pdf

â”‚       â””â”€â”€ remote_work_policy.pdf

â”‚

â”œâ”€â”€ database/

â”‚   â””â”€â”€ hr_database.db

â”‚

â”œâ”€â”€ scripts/

â”‚   â”œâ”€â”€ ingestion.py

â”‚   â”œâ”€â”€ retrieval.py

â”‚   â”œâ”€â”€ generation.py

â”‚   â”œâ”€â”€ setup_database.py

â”‚   â”œâ”€â”€ populate_database.py

â”‚   â””â”€â”€ create_users_table.py

â”‚

â”œâ”€â”€ screenshot/

â”‚

â””â”€â”€ vector_store/

&#x20;   â””â”€â”€ hr_policies/

```



**Note:** The `vector_store/` directory is generated locally and can be rebuilt from the original policy PDF files.



## Installation and Setup



### 1. Clone the Repository



```bash

git clone <YOUR_REPOSITORY_URL>

cd Smart-HR-Assistant

```



### 2. Create a Virtual Environment



```bash

python -m venv .venv

```



Activate it on Windows:



```bash

.venv\Scripts\activate

```



### 3. Install Dependencies



```bash

python -m pip install -r requirements.txt

```



### 4. Set Up Ollama



Install Ollama and download the required model:



```bash

ollama pull llama3.2:1b

```



Make sure the Ollama service is running before using the AI assistant.



### 5. Prepare the Vector Store



Build the policy vector database from the PDF documents:



```bash

python scripts/retrieval.py

```



This command loads the policy documents, generates embeddings, and creates or updates the persistent ChromaDB collection.



### 6. Run the Application



```bash

streamlit run app.py

```



The application will open in your default web browser.



## Security and Privacy



- Employees must authenticate before accessing the application.

- Employees can only access their own personal HR information.

- Unauthorized requests for other employees' private data are rejected.

- Restricted employee review files are excluded from version control.

- Sensitive credentials should not be committed to the repository.



## Testing and Validation



The project includes validation for:



- Employee authentication.

- Database integrity.

- Employee data access restrictions.

- Leave date validation.

- Leave balance validation.

- Overlapping leave request prevention.

- HR policy retrieval and source attribution.



## Future Improvements



- HR administrator dashboard.

- Enhanced analytics and reporting.

- Expanded employee self-service functionality.

- Improved AI response quality and retrieval performance.



## Project Goal



To provide an intelligent and secure HR self-service platform that simplifies employee interactions with HR information and company policies through AI-powered assistance.


