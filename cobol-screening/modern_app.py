"""
Modern Python implementation of the 1987 COBOL User Management System.

This implementation preserves the exact behavior of the original mainframe
application while using modern Python idioms and structures.

Generated with Claude Code to demonstrate automated COBOL-to-Python migration.
"""

import random
from typing import Tuple, Optional, List
from dataclasses import dataclass


@dataclass
class User:
    """Represents a user in the system."""
    username: str  # Max 20 chars (COBOL: PIC X(20))
    password: str  # Max 20 chars (COBOL: PIC X(20))
    active: bool   # COBOL: PIC 9 (0 or 1)


@dataclass
class Session:
    """Represents an active session."""
    token: int     # 6-digit number (COBOL: PIC 9(6))
    username: str  # Max 20 chars (COBOL: PIC X(20))
    active: bool   # COBOL: PIC 9 (0 or 1)


class UserManagementSystem:
    """
    Modern Python implementation of COBOL USERMGMT program.

    Preserves original behavior:
    - Fixed-size arrays (max 100 users, 50 sessions)
    - Sequential search through arrays
    - 6-digit session tokens (100000-999999)
    - Space-padded string handling (20-char limit)
    """

    MAX_USERS = 100      # COBOL: USER-TABLE with 100 entries
    MAX_SESSIONS = 50    # COBOL: SESSION-TABLE with 50 entries
    MAX_STRING_LENGTH = 20  # COBOL: PIC X(20)
    MIN_TOKEN = 100000   # COBOL: 6-digit token minimum
    MAX_TOKEN = 999999   # COBOL: 6-digit token maximum

    def __init__(self):
        """Initialize system with empty user and session tables."""
        self.users: List[Optional[User]] = []
        self.sessions: List[Optional[Session]] = []
        self.user_count = 0     # COBOL: USER-COUNT PIC 999
        self.session_count = 0  # COBOL: SESSION-COUNT PIC 999

    def reset(self) -> None:
        """
        Reset system to initial state.

        Equivalent to COBOL INITIALIZE-SYSTEM paragraph.
        """
        self.users = []
        self.sessions = []
        self.user_count = 0
        self.session_count = 0

    def _normalize_string(self, s: str) -> str:
        """
        Normalize string to match COBOL PIC X(20) behavior.

        COBOL stores strings as fixed-length space-padded fields.
        This ensures consistent comparison behavior.

        Args:
            s: Input string

        Returns:
            String truncated to 20 chars (strips spaces for comparison)
        """
        # Truncate to max length
        if len(s) > self.MAX_STRING_LENGTH:
            s = s[:self.MAX_STRING_LENGTH]
        # For comparison, we strip spaces (modern approach)
        # COBOL would pad with spaces, but for comparison we normalize
        return s.strip()

    def _find_user(self, username: str) -> Optional[User]:
        """
        Find user by username using sequential search.

        COBOL equivalent: PERFORM VARYING USER-IDX FROM 1 BY 1
                          UNTIL USER-IDX > USER-COUNT OR WS-USER-FOUND = 1

        Args:
            username: Username to search for

        Returns:
            User object if found, None otherwise
        """
        normalized_username = self._normalize_string(username)
        for user in self.users:
            if user and self._normalize_string(user.username) == normalized_username:
                return user
        return None

    def _find_session(self, token: int) -> Optional[Session]:
        """
        Find session by token using sequential search.

        COBOL equivalent: PERFORM VARYING SESS-IDX FROM 1 BY 1
                          UNTIL SESS-IDX > SESSION-COUNT OR WS-USER-FOUND = 1

        Args:
            token: Session token to search for

        Returns:
            Session object if found, None otherwise
        """
        for session in self.sessions:
            if session and session.token == token and session.active:
                return session
        return None

    def _generate_token(self) -> int:
        """
        Generate random 6-digit session token.

        COBOL equivalent: COMPUTE WS-RANDOM-NUM =
                          FUNCTION RANDOM * 900000 + 100000

        Returns:
            Random 6-digit integer (100000-999999)
        """
        return random.randint(self.MIN_TOKEN, self.MAX_TOKEN)

    def register_user(self, username: str, password: str) -> Tuple[bool, str]:
        """
        Register a new user.

        COBOL equivalent: REGISTER-USER paragraph.

        Args:
            username: Username (max 20 chars)
            password: Password (max 20 chars)

        Returns:
            (success: bool, message: str)
        """
        # Normalize inputs
        username = self._normalize_string(username)
        password = self._normalize_string(password)

        # Check if user already exists
        # COBOL: PERFORM VARYING USER-IDX FROM 1 BY 1
        #        UNTIL USER-IDX > USER-COUNT OR WS-USER-FOUND = 1
        if self._find_user(username):
            return False, "ERROR: USERNAME ALREADY EXISTS!"

        # Check if database is full
        # COBOL: IF USER-COUNT < 100
        if self.user_count >= self.MAX_USERS:
            return False, "ERROR: USER DATABASE FULL!"

        # Add new user
        # COBOL: ADD 1 TO USER-COUNT
        #        MOVE WS-USERNAME TO USER-NAME(USER-IDX)
        #        MOVE WS-PASSWORD TO USER-PASSWORD(USER-IDX)
        #        MOVE 1 TO USER-ACTIVE(USER-IDX)
        new_user = User(username=username, password=password, active=True)
        self.users.append(new_user)
        self.user_count += 1

        return True, "SUCCESS: USER REGISTERED!"

    def login(self, username: str, password: str) -> Tuple[bool, str, Optional[int]]:
        """
        Login with username and password.

        COBOL equivalent: LOGIN-USER paragraph.

        Args:
            username: Username
            password: Password

        Returns:
            (success: bool, message: str, token: Optional[int])
        """
        # Normalize inputs
        username = self._normalize_string(username)
        password = self._normalize_string(password)

        # Verify credentials
        # COBOL: PERFORM VARYING USER-IDX FROM 1 BY 1
        #        UNTIL USER-IDX > USER-COUNT OR WS-USER-FOUND = 1
        #        IF USER-NAME(USER-IDX) = WS-USERNAME
        #            IF USER-PASSWORD(USER-IDX) = WS-PASSWORD
        #                IF USER-ACTIVE(USER-IDX) = 1
        user = self._find_user(username)
        if not user:
            return False, "ERROR: INVALID CREDENTIALS!", None

        if self._normalize_string(user.password) != password:
            return False, "ERROR: INVALID CREDENTIALS!", None

        if not user.active:
            return False, "ERROR: INVALID CREDENTIALS!", None

        # Check if session table is full
        # COBOL: IF SESSION-COUNT < 50
        if self.session_count >= self.MAX_SESSIONS:
            return False, "ERROR: SESSION TABLE FULL!", None

        # Generate token and create session
        # COBOL: PERFORM GENERATE-TOKEN
        #        ADD 1 TO SESSION-COUNT
        #        MOVE WS-RANDOM-NUM TO SESSION-TOKEN(SESS-IDX)
        #        MOVE WS-USERNAME TO SESSION-USER(SESS-IDX)
        #        MOVE 1 TO SESSION-ACTIVE(SESS-IDX)
        token = self._generate_token()
        new_session = Session(token=token, username=username, active=True)
        self.sessions.append(new_session)
        self.session_count += 1

        return True, "SUCCESS: LOGIN APPROVED", token

    def change_password(
        self,
        token: int,
        old_password: str,
        new_password: str
    ) -> Tuple[bool, str]:
        """
        Change password using session token.

        COBOL equivalent: CHANGE-PASSWORD paragraph.

        Args:
            token: Session token (6-digit)
            old_password: Current password
            new_password: New password

        Returns:
            (success: bool, message: str)
        """
        # Normalize passwords
        old_password = self._normalize_string(old_password)
        new_password = self._normalize_string(new_password)

        # Validate session token
        # COBOL: PERFORM VARYING SESS-IDX FROM 1 BY 1
        #        UNTIL SESS-IDX > SESSION-COUNT OR WS-USER-FOUND = 1
        #        IF SESSION-TOKEN(SESS-IDX) = WS-TOKEN
        #            IF SESSION-ACTIVE(SESS-IDX) = 1
        session = self._find_session(token)
        if not session:
            return False, "ERROR: INVALID SESSION TOKEN!"

        # Find user and verify old password
        # COBOL: PERFORM VARYING USER-IDX FROM 1 BY 1
        #        UNTIL USER-IDX > USER-COUNT OR WS-SUCCESS-FLAG = 1
        #        IF USER-NAME(USER-IDX) = WS-TEMP-USER
        #            IF USER-PASSWORD(USER-IDX) = WS-OLD-PASSWORD
        user = self._find_user(session.username)
        if not user:
            # Shouldn't happen with valid session, but handle gracefully
            return False, "ERROR: INVALID SESSION TOKEN!"

        if self._normalize_string(user.password) != old_password:
            return False, "ERROR: OLD PASSWORD INCORRECT!"

        # Update password
        # COBOL: MOVE WS-NEW-PASSWORD TO USER-PASSWORD(USER-IDX)
        user.password = new_password

        return True, "SUCCESS: PASSWORD CHANGED!"


# Interactive CLI (mimics COBOL MENU-LOOP)
def main():
    """
    Main interactive menu loop.

    COBOL equivalent: MAIN-ROUTINE and MENU-LOOP.
    """
    system = UserManagementSystem()

    print("=" * 40)
    print("   USER MANAGEMENT SYSTEM v2.0         ")
    print("   MODERN PYTHON IMPLEMENTATION        ")
    print("=" * 40)

    while True:
        print()
        print("MAIN MENU:")
        print("1. REGISTER NEW USER")
        print("2. LOGIN")
        print("3. CHANGE PASSWORD")
        print("4. EXIT")

        try:
            choice = input("ENTER CHOICE (1-4): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSYSTEM SHUTDOWN...")
            break

        if choice == "1":
            print("--- USER REGISTRATION ---")
            username = input("ENTER USERNAME: ")
            password = input("ENTER PASSWORD: ")
            success, message = system.register_user(username, password)
            print(message)

        elif choice == "2":
            print("--- USER LOGIN ---")
            username = input("ENTER USERNAME: ")
            password = input("ENTER PASSWORD: ")
            success, message, token = system.login(username, password)
            print(message)
            if success and token:
                print(f"YOUR SESSION TOKEN: {token}")

        elif choice == "3":
            print("--- CHANGE PASSWORD ---")
            try:
                token_str = input("ENTER SESSION TOKEN: ")
                token = int(token_str)
            except ValueError:
                print("ERROR: INVALID TOKEN FORMAT!")
                continue

            old_password = input("ENTER OLD PASSWORD: ")
            new_password = input("ENTER NEW PASSWORD: ")
            success, message = system.change_password(token, old_password, new_password)
            print(message)

        elif choice == "4":
            print("SYSTEM SHUTDOWN...")
            break

        else:
            print("INVALID CHOICE. TRY AGAIN.")


if __name__ == "__main__":
    main()
