"""Pick the local SharePoint stub or the live Graph drive connector."""

from __future__ import annotations

from ccm_brain.connectors.graph_drive import GraphSharePointConnector
from ccm_brain.connectors.sharepoint import SharePointConnector
from ccm_brain.graph.settings import graph_enabled


def sharepoint_connector() -> SharePointConnector | GraphSharePointConnector:
    if graph_enabled():
        return GraphSharePointConnector()
    return SharePointConnector()
