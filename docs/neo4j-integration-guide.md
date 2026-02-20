# Hackathon Guide: Neo4j Graph Database Integration

Quick-start guide for integrating Neo4j's graph database into your hackathon project — from setup to GraphRAG.

---

## Table of Contents

1. [What is Neo4j?](#what-is-neo4j)
2. [Quick Setup](#quick-setup)
3. [Driver Installation](#driver-installation)
4. [Cypher Query Basics](#cypher-query-basics)
5. [Python Integration](#python-integration)
6. [JavaScript Integration](#javascript-integration)
7. [AI/LLM Integration (GraphRAG)](#aillm-integration-graphrag)
8. [LangChain + Neo4j](#langchain--neo4j)
9. [Vector Search](#vector-search)
10. [Hackathon Tips](#hackathon-tips)

---

## What is Neo4j?

Neo4j is a **native property graph database** that stores data as:

- **Nodes** — entities (Person, Movie, Product)
- **Relationships** — connections between nodes (ACTED_IN, PURCHASED, KNOWS)
- **Properties** — key-value attributes on nodes and relationships

Unlike relational databases that require expensive JOINs, Neo4j uses **index-free adjacency** for constant-time relationship traversal. It's ACID-compliant, uses the **Cypher** query language, and includes built-in vector search.

**Why Neo4j for a hackathon:** Graph databases excel at modeling connected data — social networks, knowledge graphs, recommendation engines, fraud detection, and especially **GraphRAG** (combining graph traversal with LLM retrieval).

---

## Quick Setup

### Option A: AuraDB Free (Cloud — No Install)

The fastest way to get started. No credit card, no time limit.

1. Go to [https://console.neo4j.io](https://console.neo4j.io)
2. Sign up for a free account
3. Click **New Instance** → select **AuraDB Free**
4. Choose a region and click **Create**
5. **Save your credentials** — you'll see a generated password (shown only once)
6. Note the **connection URI** (looks like `neo4j+s://xxxxxxxx.databases.neo4j.io`)

**Free tier limits:** 200K nodes, 400K relationships — plenty for a hackathon.

### Option B: Docker (Local)

```bash
docker run \
  --publish=7474:7474 \
  --publish=7687:7687 \
  --env NEO4J_AUTH=neo4j/hackathon123 \
  neo4j:5-community
```

Access the browser UI at [http://localhost:7474](http://localhost:7474).

**Docker Compose** (for multi-service projects):

```yaml
# docker-compose.yml
services:
  neo4j:
    image: neo4j:5-community
    ports:
      - "7474:7474"
      - "7687:7687"
    environment:
      NEO4J_AUTH: neo4j/hackathon123
    volumes:
      - neo4j_data:/data

volumes:
  neo4j_data:
```

### Option C: Neo4j Desktop (GUI App)

Download from [https://neo4j.com/download/](https://neo4j.com/download/) for a visual management experience.

---

## Driver Installation

### Python

```bash
pip install neo4j
```

> **Note:** The old `neo4j-driver` package is deprecated. Use `neo4j`.

### JavaScript

```bash
npm install neo4j-driver
```

---

## Cypher Query Basics

Cypher is Neo4j's query language. Here are the essentials:

### Create Nodes

```cypher
// Create a single node
CREATE (p:Person {name: "Alice", age: 30})

// Create multiple nodes
CREATE (a:Person {name: "Alice"}),
       (b:Person {name: "Bob"}),
       (c:Movie {title: "The Matrix", year: 1999})
```

### Create Relationships

```cypher
// Connect existing nodes
MATCH (a:Person {name: "Alice"}), (m:Movie {title: "The Matrix"})
CREATE (a)-[:WATCHED {rating: 5}]->(m)

// Create nodes and relationships together
CREATE (a:Person {name: "Charlie"})-[:FRIENDS_WITH]->(b:Person {name: "Diana"})
```

### Query Data

```cypher
// Find all people
MATCH (p:Person) RETURN p

// Find friends of Alice
MATCH (a:Person {name: "Alice"})-[:FRIENDS_WITH]->(friend)
RETURN friend.name

// Find movies watched by friends of Alice
MATCH (a:Person {name: "Alice"})-[:FRIENDS_WITH]->(friend)-[:WATCHED]->(movie:Movie)
RETURN friend.name, movie.title

// Variable-length paths (1 to 3 hops)
MATCH (a:Person {name: "Alice"})-[:KNOWS*1..3]->(connection)
RETURN connection.name

// Shortest path
MATCH path = shortestPath(
  (a:Person {name: "Alice"})-[*]-(b:Person {name: "Eve"})
)
RETURN path
```

### Update Data

```cypher
// Set properties
MATCH (p:Person {name: "Alice"})
SET p.age = 31, p.city = "San Francisco"

// Remove a property
MATCH (p:Person {name: "Alice"})
REMOVE p.city
```

### Delete Data

```cypher
// Delete a node (must have no relationships)
MATCH (p:Person {name: "Charlie"})
DELETE p

// Delete a node and all its relationships
MATCH (p:Person {name: "Charlie"})
DETACH DELETE p
```

### MERGE (Upsert — Critical for Hackathons)

```cypher
// Create if not exists, match if exists
MERGE (p:Person {name: "Alice"})
ON CREATE SET p.created = datetime()
ON MATCH SET p.lastSeen = datetime()
```

> **Tip:** Always use `MERGE` instead of `CREATE` during development so you can rerun scripts without duplicating data.

### Aggregation

```cypher
// Count, collect, average
MATCH (p:Person)-[:WATCHED]->(m:Movie)
RETURN m.title, count(p) AS watchers, avg(p.age) AS avgAge
ORDER BY watchers DESC
LIMIT 10
```

### Indexes (Create Early!)

```cypher
// Create index for faster lookups
CREATE INDEX FOR (p:Person) ON (p.name)
CREATE INDEX FOR (m:Movie) ON (m.title)

// Unique constraint
CREATE CONSTRAINT FOR (p:Person) REQUIRE p.email IS UNIQUE
```

---

## Python Integration

### Basic Connection and Queries

```python
from neo4j import GraphDatabase

# Connect
URI = "neo4j+s://xxxxxxxx.databases.neo4j.io"  # or "bolt://localhost:7687"
AUTH = ("neo4j", "your-password")
driver = GraphDatabase.driver(URI, auth=AUTH)

# Verify connection
driver.verify_connectivity()
print("Connected to Neo4j!")

# Run queries
def create_person(driver, name, age):
    with driver.session() as session:
        result = session.run(
            "CREATE (p:Person {name: $name, age: $age}) RETURN p",
            name=name, age=age
        )
        record = result.single()
        return record["p"]

def find_friends(driver, name):
    with driver.session() as session:
        result = session.run(
            """
            MATCH (p:Person {name: $name})-[:FRIENDS_WITH]->(friend)
            RETURN friend.name AS name, friend.age AS age
            """,
            name=name
        )
        return [{"name": r["name"], "age": r["age"]} for r in result]

# Usage
create_person(driver, "Alice", 30)
friends = find_friends(driver, "Alice")
print(friends)

# Always close when done
driver.close()
```

### Context Manager Pattern

```python
from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
AUTH = ("neo4j", "hackathon123")

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    records, summary, keys = driver.execute_query(
        "MATCH (p:Person) RETURN p.name AS name LIMIT 10",
        database_="neo4j"
    )
    for record in records:
        print(record["name"])
```

### Batch Data Loading

```python
# Load data efficiently with UNWIND
def batch_create_people(driver, people):
    """people = [{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]"""
    with driver.session() as session:
        session.run(
            """
            UNWIND $people AS person
            MERGE (p:Person {name: person.name})
            SET p.age = person.age
            """,
            people=people
        )
```

---

## JavaScript Integration

```javascript
const neo4j = require('neo4j-driver');

const URI = 'neo4j+s://xxxxxxxx.databases.neo4j.io';
const AUTH = neo4j.auth.basic('neo4j', 'your-password');

const driver = neo4j.driver(URI, AUTH);

async function main() {
  // Verify connection
  await driver.verifyConnectivity();
  console.log('Connected to Neo4j!');

  const session = driver.session();
  try {
    // Create data
    await session.run(
      'CREATE (p:Person {name: $name, age: $age}) RETURN p',
      { name: 'Alice', age: 30 }
    );

    // Query data
    const result = await session.run(
      'MATCH (p:Person) RETURN p.name AS name, p.age AS age'
    );

    result.records.forEach(record => {
      console.log(`${record.get('name')}, age ${record.get('age')}`);
    });
  } finally {
    await session.close();
  }

  await driver.close();
}

main().catch(console.error);
```

---

## AI/LLM Integration (GraphRAG)

GraphRAG combines **vector similarity search** with **graph traversal** for richer LLM context than vector-only RAG.

### Install GraphRAG Package

```bash
pip install neo4j-graphrag openai
```

### Basic GraphRAG Pipeline

```python
from neo4j import GraphDatabase
from neo4j_graphrag.retrievers import VectorRetriever
from neo4j_graphrag.llm.openai_llm import OpenAILLM
from neo4j_graphrag.generation import GraphRAG
from neo4j_graphrag.embeddings.openai import OpenAIEmbeddings

# Setup
driver = GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", "hackathon123"))
embedder = OpenAIEmbeddings(model="text-embedding-3-small")
llm = OpenAILLM(model_name="gpt-4o-mini")

# Create a vector index (run once)
from neo4j_graphrag.indexes import create_vector_index

create_vector_index(
    driver,
    name="document_index",
    label="Document",
    embedding_property="embedding",
    dimensions=1536,
    similarity_fn="cosine"
)

# Create a retriever
retriever = VectorRetriever(
    driver=driver,
    index_name="document_index",
    embedder=embedder
)

# Create the GraphRAG pipeline
rag = GraphRAG(
    retriever=retriever,
    llm=llm
)

# Query
response = rag.search(query="What are the main themes in the documents?")
print(response.answer)
```

### Knowledge Graph Construction from Text

```python
from neo4j_graphrag.experimental.components.text_splitters.fixed_size_splitter import FixedSizeSplitter
from neo4j_graphrag.experimental.pipeline import SimpleKGPipeline

# Build a knowledge graph from unstructured text
kg_builder = SimpleKGPipeline(
    llm=llm,
    driver=driver,
    embedder=embedder,
    text_splitter=FixedSizeSplitter(chunk_size=500, chunk_overlap=100)
)

# Feed it text
text = """
San Francisco is a city in California. It is known for the Golden Gate Bridge.
The bridge was completed in 1937. San Francisco is also home to many tech companies.
"""

await kg_builder.run_async(text=text)
# This creates nodes (City, Landmark, etc.) and relationships automatically
```

### Text2Cypher (Natural Language to Graph Queries)

```python
from neo4j_graphrag.generation import GraphRAG
from neo4j_graphrag.retrievers import Text2CypherRetriever

# Let the LLM write Cypher queries from natural language
retriever = Text2CypherRetriever(
    driver=driver,
    llm=llm
)

rag = GraphRAG(retriever=retriever, llm=llm)
response = rag.search(query="Who are Alice's friends?")
print(response.answer)
```

---

## LangChain + Neo4j

### Install

```bash
pip install langchain-neo4j langchain-openai
```

### Vector Store

```python
from langchain_neo4j import Neo4jVector
from langchain_openai import OpenAIEmbeddings

# Create a vector store backed by Neo4j
vector_store = Neo4jVector.from_texts(
    texts=["AI is transforming healthcare", "Graph databases model relationships"],
    embedding=OpenAIEmbeddings(),
    url="bolt://localhost:7687",
    username="neo4j",
    password="hackathon123"
)

# Similarity search
results = vector_store.similarity_search("How is AI used in medicine?", k=3)
for doc in results:
    print(doc.page_content)
```

### Natural Language to Cypher (QA Chain)

```python
from langchain_neo4j import GraphCypherQAChain, Neo4jGraph
from langchain_openai import ChatOpenAI

graph = Neo4jGraph(
    url="bolt://localhost:7687",
    username="neo4j",
    password="hackathon123"
)

chain = GraphCypherQAChain.from_llm(
    llm=ChatOpenAI(model="gpt-4o-mini"),
    graph=graph,
    verbose=True
)

response = chain.invoke({"query": "How many people are in the database?"})
print(response["result"])
```

---

## Vector Search

Neo4j has built-in vector indexes for similarity search.

### Create a Vector Index

```cypher
CREATE VECTOR INDEX document_embeddings
FOR (d:Document) ON (d.embedding)
OPTIONS {
  indexConfig: {
    `vector.dimensions`: 1536,
    `vector.similarity_function`: 'cosine'
  }
}
```

### Store Embeddings

```python
import openai

# Generate embedding
response = openai.embeddings.create(
    model="text-embedding-3-small",
    input="AI agents are transforming software development"
)
embedding = response.data[0].embedding

# Store in Neo4j
with driver.session() as session:
    session.run(
        """
        CREATE (d:Document {
            text: $text,
            embedding: $embedding
        })
        """,
        text="AI agents are transforming software development",
        embedding=embedding
    )
```

### Query with Vector Search

```cypher
// Find similar documents
CALL db.index.vector.queryNodes('document_embeddings', 5, $queryEmbedding)
YIELD node, score
RETURN node.text, score
ORDER BY score DESC
```

### Combine Vector + Graph (The Secret Weapon)

```cypher
// Find similar documents, then traverse the graph for context
CALL db.index.vector.queryNodes('document_embeddings', 5, $queryEmbedding)
YIELD node AS doc, score
MATCH (doc)-[:MENTIONS]->(entity)-[:RELATED_TO]->(related)
RETURN doc.text, score, collect(DISTINCT related.name) AS relatedEntities
ORDER BY score DESC
```

---

## Hackathon Tips

### Data Modeling Rules of Thumb

1. **Nouns -> Nodes** (Person, Product, Document)
2. **Verbs -> Relationships** (PURCHASED, WROTE, MENTIONS)
3. **Adjectives/metadata -> Properties** (name, price, date)
4. Use `MERGE` instead of `CREATE` so you can rerun scripts safely
5. Create indexes early on properties you filter by
6. Use `UNWIND` for batch data loading

### Quick-Win Project Ideas

| Idea | Graph Model |
|------|-------------|
| **Research Explorer** | Papers -> CITES -> Papers, Authors -> WROTE -> Papers |
| **Codebase Knowledge Graph** | Functions -> CALLS -> Functions, Files -> IMPORTS -> Files |
| **Supply Chain Tracker** | Suppliers -> PROVIDES -> Components -> USED_IN -> Products |
| **Social Network Analyzer** | Users -> FOLLOWS -> Users, Users -> LIKES -> Posts |
| **Fraud Detection** | Accounts -> TRANSFERRED -> Accounts, flagging suspicious patterns |
| **Recommendation Engine** | Users -> RATED -> Movies, find similar taste patterns |

### Environment Variables Template

```bash
export NEO4J_URI="neo4j+s://xxxxxxxx.databases.neo4j.io"
export NEO4J_USERNAME="neo4j"
export NEO4J_PASSWORD="your-password"
export OPENAI_API_KEY="sk-..."  # For embeddings/LLM in GraphRAG
```

### Common Pitfalls

- **Forgetting to close the driver** — Use context managers or `driver.close()`
- **Creating duplicates** — Use `MERGE` instead of `CREATE`
- **No indexes** — Always create indexes on properties you query by
- **Loading data one-by-one** — Use `UNWIND` for batch operations
- **AuraDB connection** — Use `neo4j+s://` protocol (TLS required)

### Useful Links

- [Neo4j Getting Started](https://neo4j.com/docs/getting-started/)
- [Cypher Manual](https://neo4j.com/docs/cypher-manual/current/)
- [Neo4j Python Driver](https://neo4j.com/docs/python-manual/current/)
- [Neo4j JavaScript Driver](https://neo4j.com/docs/javascript-manual/current/)
- [Neo4j AuraDB](https://neo4j.com/cloud/aura-free/)
- [Neo4j GraphRAG Package](https://neo4j.com/docs/neo4j-graphrag-python/current/)
- [LangChain Neo4j Integration](https://neo4j.com/labs/genai-ecosystem/langchain/)
- [LLM Knowledge Graph Builder](https://github.com/neo4j-labs/llm-graph-builder)
- [Neo4j GenAI Ecosystem](https://neo4j.com/labs/genai-ecosystem/)
