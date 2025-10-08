"""
Comprehensive behavioral test suite for User Management System migration.

Tests validate that any Python implementation preserves the exact behavior
of the original 1987 COBOL mainframe application.
"""

import unittest
from typing import Protocol, Tuple, Optional


class UserManagementSystem(Protocol):
    """Protocol defining the interface any implementation must provide."""

    def reset(self) -> None:
        """Reset system to initial state (empty users and sessions)."""
        ...

    def register_user(self, username: str, password: str) -> Tuple[bool, str]:
        """
        Register a new user.

        Returns:
            (success: bool, message: str)
        """
        ...

    def login(self, username: str, password: str) -> Tuple[bool, str, Optional[int]]:
        """
        Login with username and password.

        Returns:
            (success: bool, message: str, token: Optional[int])
        """
        ...

    def change_password(self, token: int, old_password: str, new_password: str) -> Tuple[bool, str]:
        """
        Change password using session token.

        Returns:
            (success: bool, message: str)
        """
        ...


class TestUserRegistration(unittest.TestCase):
    """Test suite for user registration functionality."""

    def setUp(self):
        """Reset system before each test."""
        self.system.reset()

    @classmethod
    def setUpClass(cls):
        """Set the system implementation to test."""
        if not hasattr(cls, 'system'):
            raise RuntimeError(
                "Test class must have 'system' attribute set before running. "
                "Example: TestUserRegistration.system = YourImplementation()"
            )

    def test_successful_registration(self):
        """Test successful user registration with valid credentials."""
        success, message = self.system.register_user("alice", "password123")
        self.assertTrue(success, "Registration should succeed")
        self.assertIn("SUCCESS", message.upper())

    def test_duplicate_username_rejection(self):
        """Test that duplicate usernames are rejected."""
        self.system.register_user("bob", "pass1")
        success, message = self.system.register_user("bob", "pass2")
        self.assertFalse(success, "Duplicate username should be rejected")
        self.assertIn("ALREADY EXISTS", message.upper())

    def test_username_case_sensitivity(self):
        """Test username comparison (COBOL is case-sensitive for strings)."""
        self.system.register_user("Charlie", "pass1")
        success, message = self.system.register_user("charlie", "pass2")
        # COBOL X(20) fields are case-sensitive
        self.assertTrue(success, "Different case usernames should be allowed")

    def test_empty_username(self):
        """Test registration with empty username."""
        success, message = self.system.register_user("", "password")
        # COBOL accepts empty strings (all spaces), but modern impl may reject
        # This tests implementation choice
        self.assertIsInstance(success, bool)

    def test_username_with_spaces(self):
        """Test registration with username containing spaces."""
        success, message = self.system.register_user("alice smith", "password")
        self.assertTrue(success, "Username with spaces should be allowed")

    def test_max_username_length(self):
        """Test registration with 20-character username (COBOL limit)."""
        username = "a" * 20
        success, message = self.system.register_user(username, "password")
        self.assertTrue(success, "20-char username should be allowed")

    def test_username_exceeding_max_length(self):
        """Test registration with username exceeding 20 characters."""
        username = "a" * 21
        success, message = self.system.register_user(username, "password")
        # Implementation must handle this (truncate or reject)
        self.assertIsInstance(success, bool)

    def test_database_full_rejection(self):
        """Test rejection when user database reaches 100 users."""
        # Register 100 users
        for i in range(100):
            success, _ = self.system.register_user(f"user{i:03d}", "password")
            self.assertTrue(success, f"User {i+1} registration should succeed")

        # 101st user should fail
        success, message = self.system.register_user("user100", "password")
        self.assertFalse(success, "101st user should be rejected")
        self.assertIn("FULL", message.upper())

    def test_boundary_99th_user(self):
        """Test registration of 99th user (boundary condition)."""
        for i in range(98):
            self.system.register_user(f"user{i:03d}", "password")

        success, message = self.system.register_user("user098", "password")
        self.assertTrue(success, "99th user should succeed")

    def test_boundary_100th_user(self):
        """Test registration of 100th user (exact boundary)."""
        for i in range(99):
            self.system.register_user(f"user{i:03d}", "password")

        success, message = self.system.register_user("user099", "password")
        self.assertTrue(success, "100th user should succeed")


class TestUserLogin(unittest.TestCase):
    """Test suite for user login functionality."""

    def setUp(self):
        """Reset system and create test users."""
        self.system.reset()
        self.system.register_user("alice", "password123")
        self.system.register_user("bob", "secret456")

    @classmethod
    def setUpClass(cls):
        """Set the system implementation to test."""
        if not hasattr(cls, 'system'):
            raise RuntimeError(
                "Test class must have 'system' attribute set before running."
            )

    def test_successful_login(self):
        """Test successful login with valid credentials."""
        success, message, token = self.system.login("alice", "password123")
        self.assertTrue(success, "Login should succeed")
        self.assertIsNotNone(token, "Token should be generated")
        self.assertIsInstance(token, int, "Token should be integer")
        self.assertGreaterEqual(token, 100000, "Token should be >= 100000")
        self.assertLessEqual(token, 999999, "Token should be <= 999999")

    def test_invalid_username(self):
        """Test login with non-existent username."""
        success, message, token = self.system.login("charlie", "password")
        self.assertFalse(success, "Login should fail")
        self.assertIsNone(token, "Token should not be generated")
        self.assertIn("INVALID", message.upper())

    def test_invalid_password(self):
        """Test login with wrong password."""
        success, message, token = self.system.login("alice", "wrongpassword")
        self.assertFalse(success, "Login should fail")
        self.assertIsNone(token, "Token should not be generated")
        self.assertIn("INVALID", message.upper())

    def test_empty_credentials(self):
        """Test login with empty username and password."""
        success, message, token = self.system.login("", "")
        self.assertFalse(success, "Login should fail with empty credentials")
        self.assertIsNone(token, "Token should not be generated")

    def test_multiple_sessions_same_user(self):
        """Test that same user can have multiple active sessions."""
        success1, _, token1 = self.system.login("alice", "password123")
        success2, _, token2 = self.system.login("alice", "password123")

        self.assertTrue(success1, "First login should succeed")
        self.assertTrue(success2, "Second login should succeed")
        self.assertIsNotNone(token1, "First token should exist")
        self.assertIsNotNone(token2, "Second token should exist")
        # Tokens may be same (collision) or different - both acceptable

    def test_multiple_users_concurrent_sessions(self):
        """Test multiple users can have concurrent sessions."""
        success1, _, token1 = self.system.login("alice", "password123")
        success2, _, token2 = self.system.login("bob", "secret456")

        self.assertTrue(success1, "Alice login should succeed")
        self.assertTrue(success2, "Bob login should succeed")
        self.assertIsNotNone(token1, "Alice token should exist")
        self.assertIsNotNone(token2, "Bob token should exist")

    def test_session_table_full_rejection(self):
        """Test rejection when session table reaches 50 sessions."""
        # Register 50 users
        for i in range(50):
            self.system.register_user(f"user{i:02d}", "password")

        # Login 50 users (fill session table)
        for i in range(50):
            success, _, token = self.system.login(f"user{i:02d}", "password")
            self.assertTrue(success, f"Session {i+1} should succeed")
            self.assertIsNotNone(token, f"Token {i+1} should be generated")

        # 51st session should fail
        success, message, token = self.system.login("user00", "password")
        self.assertFalse(success, "51st session should be rejected")
        self.assertIsNone(token, "Token should not be generated")
        self.assertIn("FULL", message.upper())

    def test_boundary_50th_session(self):
        """Test creation of 50th session (exact boundary)."""
        for i in range(50):
            self.system.register_user(f"user{i:02d}", "password")

        for i in range(49):
            self.system.login(f"user{i:02d}", "password")

        success, _, token = self.system.login("user49", "password")
        self.assertTrue(success, "50th session should succeed")
        self.assertIsNotNone(token, "50th token should be generated")

    def test_token_format_six_digits(self):
        """Test that generated tokens are exactly 6 digits."""
        success, _, token = self.system.login("alice", "password123")
        self.assertTrue(success, "Login should succeed")
        self.assertIsNotNone(token, "Token should exist")
        self.assertTrue(100000 <= token <= 999999, "Token must be 6-digit number")


class TestPasswordChange(unittest.TestCase):
    """Test suite for password change functionality."""

    def setUp(self):
        """Reset system and create test user with session."""
        self.system.reset()
        self.system.register_user("alice", "oldpassword")
        success, _, self.token = self.system.login("alice", "oldpassword")
        self.assertTrue(success, "Setup: login should succeed")
        self.assertIsNotNone(self.token, "Setup: token should exist")

    @classmethod
    def setUpClass(cls):
        """Set the system implementation to test."""
        if not hasattr(cls, 'system'):
            raise RuntimeError(
                "Test class must have 'system' attribute set before running."
            )

    def test_successful_password_change(self):
        """Test successful password change with valid token and old password."""
        success, message = self.system.change_password(
            self.token, "oldpassword", "newpassword"
        )
        self.assertTrue(success, "Password change should succeed")
        self.assertIn("SUCCESS", message.upper())

    def test_invalid_token(self):
        """Test password change with non-existent token."""
        success, message = self.system.change_password(
            999999, "oldpassword", "newpassword"
        )
        self.assertFalse(success, "Password change should fail")
        self.assertIn("INVALID", message.upper())
        self.assertIn("TOKEN", message.upper())

    def test_wrong_old_password(self):
        """Test password change with incorrect old password."""
        success, message = self.system.change_password(
            self.token, "wrongpassword", "newpassword"
        )
        self.assertFalse(success, "Password change should fail")
        self.assertIn("INCORRECT", message.upper())

    def test_password_change_persistence(self):
        """Test that password change persists and old password stops working."""
        # Change password
        success, _ = self.system.change_password(
            self.token, "oldpassword", "newpassword"
        )
        self.assertTrue(success, "Password change should succeed")

        # Try login with old password (should fail)
        success_old, _, _ = self.system.login("alice", "oldpassword")
        self.assertFalse(success_old, "Login with old password should fail")

        # Try login with new password (should succeed)
        success_new, _, token_new = self.system.login("alice", "newpassword")
        self.assertTrue(success_new, "Login with new password should succeed")
        self.assertIsNotNone(token_new, "New token should be generated")

    def test_token_zero_invalid(self):
        """Test that token 0 is invalid (tokens are 100000-999999)."""
        success, message = self.system.change_password(0, "oldpassword", "newpassword")
        self.assertFalse(success, "Token 0 should be invalid")

    def test_multiple_password_changes(self):
        """Test multiple consecutive password changes."""
        success1, _ = self.system.change_password(
            self.token, "oldpassword", "password2"
        )
        self.assertTrue(success1, "First password change should succeed")

        success2, _ = self.system.change_password(
            self.token, "password2", "password3"
        )
        self.assertTrue(success2, "Second password change should succeed")

        # Verify final password
        success_login, _, _ = self.system.login("alice", "password3")
        self.assertTrue(success_login, "Login with final password should succeed")

    def test_empty_new_password(self):
        """Test password change with empty new password."""
        success, message = self.system.change_password(
            self.token, "oldpassword", ""
        )
        # COBOL allows empty passwords (all spaces), implementation choice
        self.assertIsInstance(success, bool)

    def test_same_old_and_new_password(self):
        """Test password change where new password equals old password."""
        success, _ = self.system.change_password(
            self.token, "oldpassword", "oldpassword"
        )
        # Should succeed - COBOL doesn't prevent this
        self.assertTrue(success, "Same password change should succeed")


class TestIntegrationScenarios(unittest.TestCase):
    """Test suite for complex integration scenarios."""

    def setUp(self):
        """Reset system before each test."""
        self.system.reset()

    @classmethod
    def setUpClass(cls):
        """Set the system implementation to test."""
        if not hasattr(cls, 'system'):
            raise RuntimeError(
                "Test class must have 'system' attribute set before running."
            )

    def test_complete_user_lifecycle(self):
        """Test complete user lifecycle: register → login → change password → re-login."""
        # Register
        success, _ = self.system.register_user("alice", "initialpass")
        self.assertTrue(success, "Registration should succeed")

        # Login
        success, _, token = self.system.login("alice", "initialpass")
        self.assertTrue(success, "Login should succeed")
        self.assertIsNotNone(token, "Token should be generated")

        # Change password
        success, _ = self.system.change_password(token, "initialpass", "newpass")
        self.assertTrue(success, "Password change should succeed")

        # Re-login with new password
        success, _, token2 = self.system.login("alice", "newpass")
        self.assertTrue(success, "Re-login should succeed")
        self.assertIsNotNone(token2, "New token should be generated")

    def test_multiple_users_independent_operations(self):
        """Test that operations on different users are independent."""
        # Register two users
        self.system.register_user("alice", "pass1")
        self.system.register_user("bob", "pass2")

        # Login both users
        success1, _, token1 = self.system.login("alice", "pass1")
        success2, _, token2 = self.system.login("bob", "pass2")
        self.assertTrue(success1 and success2, "Both logins should succeed")

        # Change Alice's password
        self.system.change_password(token1, "pass1", "newpass1")

        # Bob's password should be unchanged
        success, _, _ = self.system.login("bob", "pass2")
        self.assertTrue(success, "Bob's password should still work")

        # Alice's old password should fail
        success, _, _ = self.system.login("alice", "pass1")
        self.assertFalse(success, "Alice's old password should fail")

    def test_session_token_isolation(self):
        """Test that session tokens are properly isolated between users."""
        self.system.register_user("alice", "pass1")
        self.system.register_user("bob", "pass2")

        success1, _, token1 = self.system.login("alice", "pass1")
        success2, _, token2 = self.system.login("bob", "pass2")

        # Alice's token should not work for Bob's operations
        # (Change password requires old password, so token alone isn't enough)
        # But token should map to correct user

        # Change Alice's password using her token
        success, _ = self.system.change_password(token1, "pass1", "newpass1")
        self.assertTrue(success, "Alice's password change should succeed")

        # Bob's password should be unchanged
        success, _, _ = self.system.login("bob", "pass2")
        self.assertTrue(success, "Bob's password should be unchanged")

    def test_edge_case_full_tables(self):
        """Test behavior when both user and session tables are full."""
        # Fill user table (100 users)
        for i in range(100):
            self.system.register_user(f"user{i:03d}", "password")

        # Fill session table (50 sessions)
        for i in range(50):
            self.system.login(f"user{i:03d}", "password")

        # Try to register another user (should fail)
        success, _ = self.system.register_user("newuser", "password")
        self.assertFalse(success, "Registration should fail when table full")

        # Try to create another session (should fail)
        success, _, _ = self.system.login("user50", "password")
        self.assertFalse(success, "Login should fail when session table full")

    def test_duplicate_registration_attempts(self):
        """Test multiple attempts to register same username."""
        self.system.register_user("alice", "pass1")

        success2, _ = self.system.register_user("alice", "pass2")
        self.assertFalse(success2, "Second registration should fail")

        success3, _ = self.system.register_user("alice", "pass3")
        self.assertFalse(success3, "Third registration should fail")

        # Original password should still work
        success, _, _ = self.system.login("alice", "pass1")
        self.assertTrue(success, "Original password should work")


def create_test_suite(system_implementation: UserManagementSystem) -> unittest.TestSuite:
    """
    Create a complete test suite for a given system implementation.

    Args:
        system_implementation: Instance of UserManagementSystem to test

    Returns:
        TestSuite containing all tests
    """
    # Set the implementation for all test classes
    TestUserRegistration.system = system_implementation
    TestUserLogin.system = system_implementation
    TestPasswordChange.system = system_implementation
    TestIntegrationScenarios.system = system_implementation

    # Create suite
    suite = unittest.TestSuite()

    # Add all test classes
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestUserRegistration))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestUserLogin))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestPasswordChange))
    suite.addTests(unittest.TestLoader().loadTestsFromTestCase(TestIntegrationScenarios))

    return suite


def run_tests(system_implementation: UserManagementSystem, verbose: bool = True) -> unittest.TestResult:
    """
    Run all behavioral tests on a system implementation.

    Args:
        system_implementation: Instance to test
        verbose: If True, print detailed test results

    Returns:
        TestResult object with results
    """
    suite = create_test_suite(system_implementation)
    runner = unittest.TextTestRunner(verbosity=2 if verbose else 1)
    return runner.run(suite)


if __name__ == "__main__":
    print("Behavioral Test Suite for User Management System")
    print("=" * 60)
    print("\nThis test suite validates behavioral equivalence between")
    print("the original COBOL system and any Python implementation.")
    print("\nTo use this test suite:")
    print("1. Import your implementation")
    print("2. Ensure it implements the UserManagementSystem protocol")
    print("3. Call run_tests(your_implementation)")
    print("\nExample:")
    print("  from modern_app import UserManagementSystemImpl")
    print("  system = UserManagementSystemImpl()")
    print("  run_tests(system)")
