---
inclusion: always
keywords:
  ["spec", "requirements", "design", "tasks", "implementation", "status"]
---

# Spec Workflow Management

## Critical Rule: Always Update Spec Status

**After ANY work on a spec (modification, task execution, update), you MUST update `.kiro/specs/specs-status.md`**

### When to Update

- ✅ After modifying requirements.md, design.md, or tasks.md
- ✅ After completing any task in a spec
- ✅ After running tests for a spec
- ✅ After changing spec progress or status
- ✅ After adding/removing specs
- ✅ After updating cross-references between specs
- ✅ After working on functionality that might belong to another spec
- ✅ After discovering dependencies or conflicts between specs

### What to Update in specs-status.md

1. **Progress percentage** - Reflect actual completion
2. **Status** (NOT STARTED, IN PROGRESS, COMPLETE)
3. **Completion Details** - What's done, what's pending
4. **Next Task** - Current task being worked on
5. **Last Updated** timestamp
6. **Test Coverage** - Current test status
7. **Cross-References** - Dependencies and relationships
8. **Affected Specs** - Other specs impacted by the work
9. **Design Document Updates** - Changes to architecture or interfaces

### Update Process

1. **Read current status** in specs-status.md
2. **Update relevant section** with new information
3. **Update timestamps** (Last Updated, Next Review Date)
4. **Update overall progress** if needed
5. **Verify cross-references** are still accurate
6. **Check affected specs** - Update other specs if your work impacts them
7. **Update design documents** - Ensure architecture changes are reflected
8. **Validate consistency** - Ensure no conflicts between related specs

## Cross-Spec Work Management

### When Work Spans Multiple Specs

Sometimes work done in one spec affects or belongs to another spec. **Always update all affected specs:**

#### Scenarios Requiring Cross-Spec Updates

- **Interface Changes**: Modifying protocols or data models used by multiple specs
- **Dependency Updates**: Changes that affect how specs depend on each other
- **Architecture Decisions**: Foundational changes that impact multiple components
- **Shared Component Work**: Implementing functionality that multiple specs will use
- **Integration Points**: Work that connects different specs together

#### Cross-Spec Update Process

1. **Identify Affected Specs**: List all specs that might be impacted
2. **Update Primary Spec**: Update the main spec where work was done
3. **Update Related Specs**: Update cross-references in affected specs
4. **Update Design Documents**: Ensure architecture changes are reflected everywhere
5. **Update specs-status.md**: Update all affected spec sections
6. **Validate Consistency**: Check that all specs remain aligned

#### Example Cross-Spec Scenarios

- **Working on `data-models`** → Update `storage-abstractions`, `validation-framework`, `service-layer` cross-references
- **Working on `core-utilities`** → Update ALL other specs that depend on core utilities
- **Working on `service-layer`** → Update `etl-storage-infrastructure` for Lambda deployment changes

### Cross-Reference Maintenance

- **Bidirectional Updates**: If Spec A references Spec B, ensure Spec B references Spec A
- **Dependency Chains**: Update entire dependency chains when interfaces change
- **Integration Points**: Document how specs integrate and update when integration changes
- **Shared Resources**: Track which specs share common components or interfaces

## Spec Development Workflow

### 1. Requirements First

- Start with requirements.md defining what the component should do
- Use user stories and acceptance criteria
- Define clear scope and boundaries

### 2. Design Document

- Create design.md with architecture and correctness properties
- Include data models, interfaces, and implementation strategy
- Define property-based testing approach

### 3. Implementation Tasks

- Generate tasks.md with actionable implementation steps
- Reference specific requirements in each task
- Include testing and validation steps

### 4. Execute and Track

- Execute tasks incrementally
- Update task status (not_started, queued, in_progress, completed)
- **ALWAYS update specs-status.md after each task**

### 5. Validation and Completion

- Run property-based tests to verify correctness properties
- Ensure all requirements are implemented
- Mark spec as COMPLETE in specs-status.md

## Spec Status Tracking

### Status Levels

- **NOT STARTED** - Only requirements.md exists
- **IN PROGRESS** - Design and/or tasks exist, implementation ongoing
- **COMPLETE** - All requirements implemented, tests passing

### Progress Calculation

- Requirements only: 0-10%
- Requirements + Design: 10-25%
- Requirements + Design + Tasks: 25-40%
- Implementation started: 40-80%
- Implementation complete: 80-95%
- All tests passing: 95-100%

### Cross-Reference Maintenance

- Update dependency relationships when specs change
- Verify "Used by" and "Depends on" sections
- Update integration points between specs

## Quality Gates

### Before Marking Complete

- ✅ All requirements implemented
- ✅ All correctness properties tested
- ✅ Property-based tests passing (100+ iterations)
- ✅ Unit tests passing
- ✅ Integration tests passing
- ✅ Documentation updated
- ✅ **specs-status.md updated**

### Continuous Validation

- Update specs-status.md immediately after any change
- Keep progress percentages realistic and accurate
- Maintain clear next steps for each spec
- Document blockers and dependencies

## Automation Opportunities

### Hooks for Status Updates

Consider creating hooks that automatically remind to update specs-status.md:

- After modifying any .md file in .kiro/specs/
- After completing tasks (when task status changes to completed)
- After running tests in spec directories

### Status Validation

- Verify specs-status.md is updated within 1 hour of spec changes
- Check that progress percentages align with actual completion
- Validate cross-references are bidirectional and accurate

## Example Status Update

```markdown
### 2. ETL Architecture Layout 🚧

**Status:** IN PROGRESS → COMPLETE
**Progress:** 85% → 100%
**Last Updated:** 2026-01-17 → 2026-01-17

#### Completion Details

- ✅ All 12 tasks completed
- ✅ Directory structure created
- ✅ Placeholder files with proper documentation
- ✅ Development tooling configured
- ✅ Property tests passing

#### Next Task

**None** - Scaffolding complete. Ready for other specs to implement.
```

## Remember: Spec Status is Living Documentation

The specs-status.md file is the **single source of truth** for project progress. Keeping it updated ensures:

- Accurate project visibility
- Clear next steps for development
- Proper dependency tracking
- Realistic timeline estimation
- Effective team coordination

**Make updating specs-status.md a habit after every spec-related activity.**

## Following the etl-architecture-layout Example

Since we just refactored the **etl-architecture-layout** spec from integration architecture to pure scaffolding, this is a perfect example of cross-spec work that requires updates:

### Required Updates After This Change

1. **Update etl-architecture-layout status** - Reflect the refactored scope and requirements
2. **Update service-layer cross-references** - Now responsible for service implementations
3. **Update validation-framework cross-references** - Now responsible for validation orchestration
4. **Update storage-abstractions cross-references** - Now responsible for storage operations
5. **Update data-models cross-references** - Now responsible for protocol definitions
6. **Update specs-status.md** - Reflect new responsibilities and dependencies
7. **Update dependency graph** - Show new relationships between specs

This refactoring demonstrates why cross-spec updates are critical - changing one spec's scope affects multiple other specs' responsibilities and relationships.
