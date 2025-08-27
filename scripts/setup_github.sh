#!/bin/bash

# GitHub Repository Setup Script for Lesson Planner
echo "Setting up GitHub repository for Lesson Planner..."

# Check if gh CLI is installed
if ! command -v gh &> /dev/null; then
    echo "GitHub CLI (gh) is not installed. Please install it first:"
    echo "  macOS: brew install gh"
    echo "  Or visit: https://cli.github.com/"
    exit 1
fi

# Check if user is authenticated
if ! gh auth status &> /dev/null; then
    echo "Please authenticate with GitHub first:"
    echo "  gh auth login"
    exit 1
fi

# Create the repository
echo "Creating GitHub repository: lesson-planner"
gh repo create lesson-planner \
    --description "A comprehensive web application for mapping curriculum lessons to school calendars with support for various lesson formats and duration patterns" \
    --public \
    --source=. \
    --remote=origin \
    --push

if [ $? -eq 0 ]; then
    echo "✅ Repository created successfully!"
    echo "Repository URL: https://github.com/JoshWise/lesson-planner"
    
    # Push all branches
    echo "Pushing all branches to GitHub..."
    git push -u origin main
    git push -u origin develop
    git push -u origin testing
    
    echo "✅ All branches pushed to GitHub!"
    echo ""
    echo "🎉 Repository setup complete!"
    echo ""
    echo "Branch structure:"
    echo "  main     - Production-ready code"
    echo "  develop  - Development branch"
    echo "  testing  - Testing branch"
else
    echo "❌ Failed to create repository. Please check your GitHub permissions."
    exit 1
fi
