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
        determines the correct IAM role ARN for each profile by actively
        querying AWS rather than using string manipulation.
        """
        instance_profiles = self._ws.instance_profiles.list()
        result_instance_profiles = []
        for instance_profile in instance_profiles:
            iam_role_arn = instance_profile.iam_role_arn
            
            # If no role ARN is provided, query AWS to get the actual attached role
            if not iam_role_arn:
                # Extract instance profile name from ARN
                instance_profile_name_match = re.match(
                    r"arn:aws:iam::[0-9]+:instance-profile\/([a-zA-Z0-9+=,.@_-]*)$",
                    instance_profile.instance_profile_arn
                )
                if instance_profile_name_match:
                    instance_profile_name = instance_profile_name_match.group(1)
                    # Query AWS to get the actual attached role ARN
                    iam_role_arn = self._aws_resources.get_instance_profile_role_arn(
                        instance_profile_name
                    )
            
            result_instance_profiles.append(
                AWSInstanceProfile(instance_profile.instance_profile_arn, iam_role_arn)
            )

        return result_instance_profiles

    def get_instance_profiles(self) -> list[AWSInstanceProfile]:
        """Public method to get all instance profiles with resolved role ARNs."""
        return list(self._get_instance_profiles())
