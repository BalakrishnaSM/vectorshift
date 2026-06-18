from collections import defaultdict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PipelineRequest(BaseModel):
    nodes: list
    edges: list


@app.get("/")
def read_root():
    return {"Ping": "Pong"}


def is_dag(nodes, edges):

    graph = defaultdict(list)

    for edge in edges:
        graph[edge["source"]].append(
            edge["target"]
        )

    visited = set()
    recursion_stack = set()

    def dfs(node):

        if node in recursion_stack:
            return False

        if node in visited:
            return True

        visited.add(node)
        recursion_stack.add(node)

        for neighbour in graph[node]:
            if not dfs(neighbour):
                return False

        recursion_stack.remove(node)

        return True

    for node in nodes:

        node_id = node["id"]

        if node_id not in visited:

            if not dfs(node_id):
                return False

    return True


@app.post("/pipelines/parse")
def parse_pipeline(
    payload: PipelineRequest,
):

    num_nodes = len(payload.nodes)

    num_edges = len(payload.edges)

    dag_status = is_dag(
        payload.nodes,
        payload.edges,
    )

    return {
        "num_nodes": num_nodes,
        "num_edges": num_edges,
        "is_dag": dag_status,
    }