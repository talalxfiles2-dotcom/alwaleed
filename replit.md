# Study Tracker Platform - منصة التتبع الدراسي

## Overview

This is an Arabic educational platform designed for 11th-grade students to track and organize their studies across four scientific subjects: Advanced Mathematics, Physics, Chemistry, and Biology. The application provides a comprehensive study tracking system with progress monitoring, scheduling capabilities, and motivational features including points and achievements.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Template Engine**: Jinja2 templates with Flask for server-side rendering
- **UI Framework**: Bootstrap 5 RTL for responsive Arabic interface design
- **Styling**: Custom CSS with CSS variables for theming support
- **Icons**: Font Awesome for consistent iconography
- **Typography**: Google Fonts (Cairo) optimized for Arabic text rendering
- **JavaScript**: Vanilla JavaScript for client-side interactions and local storage synchronization

### Backend Architecture
- **Web Framework**: Flask with Python for lightweight web application development
- **Database ORM**: SQLAlchemy with declarative base for database operations
- **Session Management**: Flask's built-in session handling with configurable secret keys
- **File Handling**: Werkzeug for secure file uploads with size limitations (16MB)
- **PDF Generation**: ReportLab for generating study reports and progress documents
- **Middleware**: ProxyFix for proper handling of proxy headers in deployment

### Data Storage Solutions
- **Primary Database**: SQLite for development with PostgreSQL support via environment configuration
- **Connection Pooling**: SQLAlchemy engine with connection recycling and pre-ping health checks
- **Local Storage**: Browser localStorage for theme preferences and offline data synchronization
- **File Storage**: Local filesystem storage in static/uploads directory for profile images

### Database Schema Design
- **Students Table**: User profiles with customization options (theme colors, dark mode, points)
- **Subjects Table**: Four predefined scientific subjects with progress tracking
- **Units Table**: Hierarchical organization within subjects with completion percentages
- **Lessons Table**: Individual lesson tracking with completion status
- **Study Schedule Table**: Calendar integration for exam dates and study planning
- **Achievements Table**: Gamification system for student motivation

### Authentication and Authorization
- **Session-based Authentication**: Flask sessions for user state management
- **Single User System**: Designed for individual student use with automatic student creation
- **Security**: Secure filename handling for uploads and CSRF protection through secret keys

## External Dependencies

### Core Framework Dependencies
- **Flask**: Web application framework
- **SQLAlchemy**: Database ORM and migration support
- **Werkzeug**: WSGI utilities and security helpers

### Frontend Libraries
- **Bootstrap 5 RTL**: CSS framework with right-to-left language support
- **Font Awesome**: Icon library for consistent UI elements
- **Google Fonts**: Arabic typography (Cairo font family)
- **Chart.js**: Data visualization for statistics and progress charts

### Document Generation
- **ReportLab**: PDF generation for study reports and progress tracking
- **Python-bidi**: Bidirectional text support for Arabic PDF content

### Development and Deployment
- **Environment Variables**: Configuration management for database URLs and secrets
- **Static File Serving**: Flask's static file handling for CSS, JS, and uploaded images
- **Logging**: Python's built-in logging for debugging and monitoring

### Browser APIs
- **Local Storage**: Client-side data persistence for themes and offline capability
- **File API**: Image upload handling for profile pictures
- **Responsive Design**: Mobile-first approach with Bootstrap's grid system