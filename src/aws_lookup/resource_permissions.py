"""
AWS Resource Permissions module for managing instance profile access.
"""
import re
from collections.abc import Iterable
from dataclasses import dataclass

from .aws_resources import AWSResources, AWSInstanceProfile


@dataclass
class InstanceProfileInfo:
    """Simulates workspace instance profile information from SDK."""
    instance_profile_arn: str
    iam_role_arn: str | None = None


class WorkspaceClient:
    """Minimal stub for workspace client to list instance profiles."""
    
    def __init__(self, instance_profiles: list[InstanceProfileInfo] | None = None):
        self._instance_profiles = instance_profiles or []
    
    @property
    def instance_profiles(self):
        return self
    
    def list(self) -> list[InstanceProfileInfo]:
        return self._instance_profiles


class AWSResourcePermissions:
    """Handles AWS resource permissions for instance profiles."""

    def __init__(
        self,
        ws: WorkspaceClient,
        aws_resources: AWSResources,
    ):
        self._aws_resources = aws_resources
        self._ws = ws

    def _get_instance_profiles(self) -> Iterable[AWSInstanceProfile]:
        """
        Retrieve instance profiles and resolve their IAM role ARNs.
        
        This method fetches all instance profiles from the workspace and
        determines the correct IAM role ARN for each profile.
        """
        instance_profiles = self._ws.instance_profiles.list()
        result_instance_profiles = []
        for instance_profile in instance_profiles:
            if not instance_profile.iam_role_arn:
                # Derive role ARN by replacing 'instance-profile' with 'role'
                instance_profile.iam_role_arn = instance_profile.instance_profile_arn.replace(
                    "instance-profile", "role"
                )
            result_instance_profiles.append(
                AWSInstanceProfile(instance_profile.instance_profile_arn, instance_profile.iam_role_arn)
            )

        return result_instance_profiles

    def get_instance_profiles(self) -> list[AWSInstanceProfile]:
        """Public method to get all instance profiles with resolved role ARNs."""
        return list(self._get_instance_profiles())
