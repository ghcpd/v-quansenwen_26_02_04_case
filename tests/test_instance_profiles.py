"""
Tests for AWS Instance Profile Role Lookup functionality.
"""
import pytest

from aws_lookup.aws_resources import AWSResources, AWSInstanceProfile
from aws_lookup.resource_permissions import (
    AWSResourcePermissions,
    WorkspaceClient,
    InstanceProfileInfo,
)


class TestInstanceProfileRoleLookup:
    """Test suite for instance profile role resolution."""

    def test_role_name_matches_instance_profile_name(self):
        """
        Test case where instance profile name matches role name.
        
        When the role name is the same as the instance profile name,
        the lookup should correctly resolve to the same name.
        """
        def mock_command_runner(command: str) -> tuple[int, str, str]:
            """Mock AWS CLI that returns instance profile with matching role."""
            if "get-instance-profile" in command:
                return 0, '''{
                    "InstanceProfile": {
                        "InstanceProfileName": "role1",
                        "Arn": "arn:aws:iam::12345:instance-profile/role1",
                        "Roles": [
                            {
                                "RoleName": "role1",
                                "Arn": "arn:aws:iam::12345:role/role1"
                            }
                        ]
                    }
                }''', ""
            return 0, "", ""

        instance_profiles = [
            InstanceProfileInfo(
                instance_profile_arn="arn:aws:iam::12345:instance-profile/role1",
                iam_role_arn=None,  # Role ARN not provided
            )
        ]
        
        ws = WorkspaceClient(instance_profiles)
        aws = AWSResources("profile", mock_command_runner)
        permissions = AWSResourcePermissions(ws, aws)
        
        profiles = permissions.get_instance_profiles()
        
        assert len(profiles) == 1
        assert profiles[0].role_name == "role1"
        assert profiles[0].iam_role_arn == "arn:aws:iam::12345:role/role1"

    def test_role_name_different_from_instance_profile_name(self):
        """
        Test case where the instance profile name differs from the attached role name.
        
        When an instance profile has a different name than its attached role,
        the system should correctly resolve the actual role ARN by querying AWS.
        """
        def mock_command_runner(command: str) -> tuple[int, str, str]:
            """Mock AWS CLI that returns instance profile with different role."""
            if "get-instance-profile" in command:
                return 0, '''{
                    "InstanceProfile": {
                        "InstanceProfileName": "data-engineering-profile",
                        "Arn": "arn:aws:iam::12345:instance-profile/data-engineering-profile",
                        "Roles": [
                            {
                                "RoleName": "data-engineering-role",
                                "Arn": "arn:aws:iam::12345:role/data-engineering-role"
                            }
                        ]
                    }
                }''', ""
            return 0, "", ""

        instance_profiles = [
            InstanceProfileInfo(
                instance_profile_arn="arn:aws:iam::12345:instance-profile/data-engineering-profile",
                iam_role_arn=None,  # Role ARN not provided by workspace
            )
        ]
        
        ws = WorkspaceClient(instance_profiles)
        aws = AWSResources("profile", mock_command_runner)
        permissions = AWSResourcePermissions(ws, aws)
        
        profiles = permissions.get_instance_profiles()
        
        assert len(profiles) == 1
        # The role should be resolved to the actual attached role
        assert profiles[0].role_name == "data-engineering-role"
        assert profiles[0].iam_role_arn == "arn:aws:iam::12345:role/data-engineering-role"

    def test_instance_profile_name_contains_instance_profile_keyword(self):
        """
        Test case where instance profile name contains 'instance-profile' substring.
        
        When the instance profile name contains 'instance-profile' (e.g., 
        'data-engineering-instance-profile'), the simple string replacement
        approach incorrectly modifies the name. The actual attached role
        has a completely different name.
        """
        def mock_command_runner(command: str) -> tuple[int, str, str]:
            """Mock AWS CLI response."""
            if "get-instance-profile" in command:
                return 0, '''{
                    "InstanceProfile": {
                        "InstanceProfileName": "data-engineering-instance-profile",
                        "Arn": "arn:aws:iam::12345:instance-profile/data-engineering-instance-profile",
                        "Roles": [
                            {
                                "RoleName": "actual-attached-role",
                                "Arn": "arn:aws:iam::12345:role/actual-attached-role"
                            }
                        ]
                    }
                }''', ""
            return 0, "", ""

        instance_profiles = [
            InstanceProfileInfo(
                instance_profile_arn="arn:aws:iam::12345:instance-profile/data-engineering-instance-profile",
                iam_role_arn=None,
            )
        ]
        
        ws = WorkspaceClient(instance_profiles)
        aws = AWSResources("profile", mock_command_runner)
        permissions = AWSResourcePermissions(ws, aws)
        
        profiles = permissions.get_instance_profiles()
        
        assert len(profiles) == 1
        # The role should be the actual attached role, not a mangled name
        assert profiles[0].role_name == "actual-attached-role"
        assert profiles[0].iam_role_arn == "arn:aws:iam::12345:role/actual-attached-role"

    def test_instance_profile_with_provided_role_arn(self):
        """
        Test case where iam_role_arn is already provided correctly.
        
        When the workspace already provides the correct iam_role_arn,
        the lookup should still fetch from AWS to ensure accuracy.
        """
        def mock_command_runner(command: str) -> tuple[int, str, str]:
            """Mock AWS CLI response returning the actual role."""
            if "get-instance-profile" in command:
                return 0, '''{
                    "InstanceProfile": {
                        "InstanceProfileName": "my-profile",
                        "Arn": "arn:aws:iam::12345:instance-profile/my-profile",
                        "Roles": [
                            {
                                "RoleName": "my-role",
                                "Arn": "arn:aws:iam::12345:role/my-role"
                            }
                        ]
                    }
                }''', ""
            return 0, "", ""

        instance_profiles = [
            InstanceProfileInfo(
                instance_profile_arn="arn:aws:iam::12345:instance-profile/my-profile",
                iam_role_arn="arn:aws:iam::12345:role/my-role",
            )
        ]
        
        ws = WorkspaceClient(instance_profiles)
        aws = AWSResources("profile", mock_command_runner)
        permissions = AWSResourcePermissions(ws, aws)
        
        profiles = permissions.get_instance_profiles()
        
        assert len(profiles) == 1
        assert profiles[0].role_name == "my-role"
        assert profiles[0].iam_role_arn == "arn:aws:iam::12345:role/my-role"


class TestAWSResourcesInstanceProfileLookup:
    """Test AWS Resources instance profile role ARN lookup."""

    def test_get_instance_profile_role_arn_success(self):
        """Test successful lookup of instance profile role ARN."""
        def mock_runner(command: str) -> tuple[int, str, str]:
            return 0, '''{
                "InstanceProfile": {
                    "Path": "/",
                    "InstanceProfileName": "instance_profile_1",
                    "InstanceProfileId": "778899",
                    "Arn": "arn:aws:iam::12345678:instance-profile/instance_profile_1",
                    "CreateDate": "2024-01-01T12:00:00+00:00",
                    "Roles": [
                        {
                            "Path": "/",
                            "RoleName": "role_1",
                            "RoleId": "445566",
                            "Arn": "arn:aws:iam::12345678:role/role_1",
                            "CreateDate": "2024-01-01T12:00:00+00:00"
                        }
                    ]
                }
            }''', ""

        aws = AWSResources("profile", mock_runner)
        result = aws.get_instance_profile_role_arn("instance_profile_1")
        assert result == "arn:aws:iam::12345678:role/role_1"

    def test_get_instance_profile_role_arn_not_found(self):
        """Test lookup returns None when instance profile not found."""
        def mock_runner(command: str) -> tuple[int, str, str]:
            return 0, "", ""

        aws = AWSResources("profile", mock_runner)
        result = aws.get_instance_profile_role_arn("nonexistent")
        assert result is None

    def test_get_instance_profile_role_arn_no_roles_attached(self):
        """Test lookup returns None when no roles are attached."""
        def mock_runner(command: str) -> tuple[int, str, str]:
            return 0, '''{
                "InstanceProfile": {
                    "Path": "/",
                    "InstanceProfileName": "instance_profile_1",
                    "InstanceProfileId": "778899",
                    "Arn": "arn:aws:iam::12345678:instance-profile/instance_profile_1"
                }
            }''', ""

        aws = AWSResources("profile", mock_runner)
        result = aws.get_instance_profile_role_arn("instance_profile_1")
        assert result is None
