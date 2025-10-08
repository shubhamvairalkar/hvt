# Behavioral Specification: User Management System

## Overview
This document defines the exact behavioral requirements that must be preserved when migrating the 1987 COBOL User Management System to any modern implementation (e.g., Python).

## System Constraints

### Data Limits
- **Maximum Users**: 100
- **Maximum Sessions**: 50
- **Username Length**: 20 characters (space-padded in COBOL)
- **Password Length**: 20 characters (space-padded in COBOL)
- **Session Token Format**: 6-digit numeric (100000-999999)

### Data Structures
- Users are stored in a fixed-size array with sequential indexing (1-based in COBOL)
- Sessions are stored in a fixed-size array with sequential indexing (1-based in COBOL)
- User entries contain: username, password, active flag (0 or 1)
- Session entries contain: token (6-digit), username, active flag (0 or 1)

## Core Operations

### 1. User Registration

**Inputs:**
- Username (string, up to 20 characters)
- Password (string, up to 20 characters)

**Behavior:**
1. Check if username already exists in the user table
   - Search sequentially from first user to `USER-COUNT`
   - Match is based on username equality (after space padding normalization)
2. If user exists: return error "USERNAME ALREADY EXISTS"
3. If user count >= 100: return error "USER DATABASE FULL"
4. If neither condition met:
   - Increment user count
   - Store username and password at position `USER-COUNT`
   - Set active flag to 1
   - Return success "USER REGISTERED"

**Edge Cases:**
- ✅ First user registration (user count = 0)
- ✅ Duplicate username registration (exact match)
- ✅ 100th user registration (boundary)
- ✅ 101st user registration (overflow - should fail)
- ✅ Username/password with spaces
- ✅ Empty username/password

### 2. User Login

**Inputs:**
- Username (string)
- Password (string)

**Behavior:**
1. Search for user in user table (1 to `USER-COUNT`)
2. If username matches:
   - Check if password matches
   - Check if user is active (flag = 1)
3. If all checks pass:
   - Generate random 6-digit session token (100000-999999)
   - If session count >= 50: return error "SESSION TABLE FULL"
   - Otherwise:
     - Increment session count
     - Store token, username, and active flag (1) at position `SESSION-COUNT`
     - Return success with token
4. If any check fails: return error "INVALID CREDENTIALS"

**Edge Cases:**
- ✅ Valid credentials (username + password + active user)
- ✅ Invalid username
- ✅ Valid username but wrong password
- ✅ Inactive user (active flag = 0)
- ✅ Multiple logins by same user (creates multiple sessions)
- ✅ 50th session creation (boundary)
- ✅ 51st session creation (overflow - should fail)
- ✅ Token uniqueness not guaranteed (COBOL uses simple random)

### 3. Change Password

**Inputs:**
- Session token (6-digit numeric)
- Old password (string)
- New password (string)

**Behavior:**
1. Search for session token in session table (1 to `SESSION-COUNT`)
2. If token found and session is active (flag = 1):
   - Extract username from session
3. If token not found or inactive: return error "INVALID SESSION TOKEN"
4. If token valid:
   - Search for user by username (1 to `USER-COUNT`)
   - If found and old password matches:
     - Update password to new password
     - Return success "PASSWORD CHANGED"
   - If found but old password doesn't match:
     - Return error "OLD PASSWORD INCORRECT"
   - If user not found: (shouldn't happen with valid session, but handle gracefully)

**Edge Cases:**
- ✅ Valid token + correct old password
- ✅ Valid token + wrong old password
- ✅ Invalid token (not in session table)
- ✅ Inactive session (active flag = 0)
- ✅ Token format validation (must be 6-digit numeric)
- ✅ Password change then login with new password

## Critical Behavioral Requirements

### String Handling
- COBOL uses fixed-length space-padded strings (PIC X(20))
- "admin" in COBOL is stored as "admin               " (20 chars)
- Username/password comparison must handle space padding consistently
- Modern implementation must either:
  - Strip/trim strings for comparison, OR
  - Pad strings to match COBOL behavior

### Numeric Handling
- User count and session count are 3-digit numerics (PIC 999, max 999)
- Active flags are single digits (PIC 9, value 0 or 1)
- Session tokens are 6-digit numerics (PIC 9(6), range 100000-999999)

### Search Behavior
- All searches are sequential (linear search)
- Search stops at first match (early termination)
- Search only covers active records (1 to COUNT, not entire array)

### Token Generation
- COBOL uses `FUNCTION RANDOM * 900000 + 100000`
- Generates tokens in range [100000, 999999]
- NOT cryptographically secure
- Collisions possible (not checked in COBOL)

### Session Management
- Sessions persist until system shutdown (no expiration)
- Multiple sessions can exist for same user
- Sessions remain active indefinitely once created
- No logout mechanism in original system

### Error Handling
- System continues after errors (doesn't crash)
- Each operation returns clear success/error message
- No partial state updates on failure

## Test Coverage Requirements

Any test suite validating migration correctness MUST include:

1. **Registration Tests** (5+ tests)
   - Successful registration
   - Duplicate username rejection
   - Database full rejection
   - Boundary testing (99th, 100th, 101st user)
   - Special characters/spaces in credentials

2. **Login Tests** (6+ tests)
   - Valid credentials
   - Invalid username
   - Invalid password
   - Inactive user
   - Session table full
   - Multiple concurrent sessions

3. **Password Change Tests** (5+ tests)
   - Valid token + correct old password
   - Valid token + wrong old password
   - Invalid token
   - Inactive session
   - Password change persistence

4. **Integration Tests** (3+ tests)
   - Register → Login → Change Password flow
   - Multiple users with multiple sessions
   - Edge case combinations (full tables, duplicate operations)

## Success Criteria

A migrated system is considered **behaviorally equivalent** if:
- ✅ All core operations produce identical outcomes (success/failure)
- ✅ All error messages match semantic meaning (exact text not required)
- ✅ All edge cases handled identically
- ✅ Data limits enforced correctly (100 users, 50 sessions)
- ✅ Token generation follows same pattern (6-digit, range 100000-999999)
- ✅ String comparison behavior matches (space-padding handled correctly)
- ✅ Session-user mapping preserved correctly
