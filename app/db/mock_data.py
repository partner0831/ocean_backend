# Datos mock de miners
MOCK_MINERS = [
    {
        "coldkey": "5FzrjH7Uiq7qPTCGKRS3VTH5uU7jWFVJs1YQnJktBhj5srQ8",
        "liquidity": 200,
        "apy": 7.5,
        "weights": [
            {"id": 34, "weight": 0.5},
            {"id": 8, "weight": 0.5}
        ]
    },
    {
        "coldkey": "5GmvvaEF5zXb26Fz9rCqDW557CtERHpNehXCPcNoHGKuttvY",
        "liquidity": 180,
        "apy": 8.2,
        "weights": [
            {"id": 34, "weight": 0.6},
            {"id": 13, "weight": 0.4}
        ]
    }
]

# Para /votes_summary
SUBNET_WEIGHTS = [
    { "id": 1, "name": "Subnet 1 - Text Generation", "value": 0.15, "color": "#3B82F6" },
    { "id": 8, "name": "Subnet 8 - Time Series", "value": 0.15, "color": "#06B6D4" },
    { "id": 13, "name": "Subnet 13 - Dataverse", "value": 0.2, "color": "#0EA5E9" },
    { "id": 18, "name": "Subnet 18 - Cortex", "value": 0.12, "color": "#14B8A6" },
    { "id": 21, "name": "Subnet 21 - FileTAO", "value": 0.08, "color": "#10B981" },
    { "id": 23, "name": "Subnet 23 - NicheImage", "value": 0.1, "color": "#22D3EE" },
    { "id": 31, "name": "Subnet 31 - Healthcare", "value": 0.1, "color": "#0891B2" },
]

# Para /liquidity_summary
LIQUIDITY_DATA = [
    { "id": 1, "name": "Subnet 1 - Text Generation", "value": 10.5, "color": "#3B82F6" },
    { "id": 8, "name": "Subnet 8 - Time Series", "value": 6.3, "color": "#06B6D4" },
    { "id": 13, "name": "Subnet 13 - Dataverse", "value": 8.4, "color": "#0EA5E9" },
    { "id": 18, "name": "Subnet 18 - Cortex", "value": 5.04, "color": "#14B8A6" },
    { "id": 21, "name": "Subnet 21 - FileTAO", "value": 3.36, "color": "#10B981" },
    { "id": 23, "name": "Subnet 23 - NicheImage", "value": 4.2, "color": "#22D3EE" },
    { "id": 31, "name": "Subnet 31 - Healthcare", "value": 4.2, "color": "#0891B2" },
]
