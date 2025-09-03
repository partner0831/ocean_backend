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
VOTE_WEIGHTS = [
    { "id": 62, "name": "Subnet 62 - ridges", "value": 0.3, "color": "#3B82F6" },
    { "id": 64, "name": "Subnet 64 - chutes", "value": 0.3, "color": "#06B6D4" },
    { "id": 66, "name": "Subnet 66 - oceans", "value": 0.4, "color": "#0EA5E9" },
]

# Para /votes_summary
SUBNET_WEIGHTS = [
    { "id": 1, "name": "Subnet 1 - Text Generation", "value": 0.15, "color": "#3B82F6" },
    { "id": 8, "name": "Subnet 8 - Time Series", "value": 0.15, "color": "#06B6D4" },
    { "id": 13, "name": "Subnet 13 - Dataverse", "value": 0.2, "color": "#0EA5E9" },
    { "id": 18, "name": "Subnet 18 - Cortex", "value": 0.12, "color": "#14B8A6" },
    { "id": 21, "name": "Subnet 21 - FileTAO", "value": 0.08, "color": "#10B981" },
    { "id": 23, "name": "Subnet 23 - NicheImage", "value": 0.1, "color": "#22D3EE" },
    { "id": 31, "name": "Subnet 31 - Healthcare", "value": 0.2, "color": "#0891B2" },
]

COLOR_PALETTE = [
    "#3B82F6", "#06B6D4", "#0EA5E9", "#14B8A6", "#10B981", "#22D3EE", "#0891B2", "#F97316",
    "#E11D48", "#8B5CF6", "#6366F1", "#84CC16", "#F59E0B", "#EC4899", "#7C3AED", "#D97706",
    "#059669", "#4B5563", "#9333EA", "#EF4444", "#2563EB", "#16A34A", "#F43F5E", "#DC2626",
    "#1D4ED8", "#CA8A04", "#0284C7", "#BE185D", "#A21CAF", "#C026D3", "#7E22CE", "#5B21B6"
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
