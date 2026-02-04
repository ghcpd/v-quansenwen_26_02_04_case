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
            # Extract the instance profile name from the ARN using the AWSResources regex.
            profile_name = None
            profile_match = re.match(AWSResources.ROLE_NAME_REGEX, instance_profile.instance_profile_arn)
            if profile_match:
                profile_name = profile_match.group(1)
            else:
                # Fallback: use the text after the last '/'
                if "/" in instance_profile.instance_profile_arn:
                    profile_name = instance_profile.instance_profile_arn.split("/")[-1]

            # Query AWS to determine the actual role ARN attached to the instance profile.
            resolved_role_arn = None
            if profile_name:
                resolved_role_arn = self._aws_resources.get_instance_profile_role_arn(profile_name)

            # Prefer the resolved role ARN from AWS if available; otherwise keep provided value (might be None).
            final_role_arn = resolved_role_arn if resolved_role_arn is not None else instance_profile.iam_role_arn

            result_instance_profiles.append(
                AWSInstanceProfile(instance_profile.instance_profile_arn, final_role_arn)
            )

        return result_instance_profiles

    def get_instance_profiles(self) -> list[AWSInstanceProfile]:
        """Public method to get all instance profiles with resolved role ARNs."""
        return list(self._get_instance_profiles())
