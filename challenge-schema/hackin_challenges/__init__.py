"""Challenge definitions: manifest schema, Compose policy, and loader.

Shared by the control plane and the provisioning service so that both apply the
same rules. It only reads files and never talks to Docker.
"""

from hackin_challenges.loader import Challenge, LoadResult, Problem, load_challenges

__all__ = ["Challenge", "LoadResult", "Problem", "load_challenges"]
