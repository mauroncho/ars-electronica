# AGENTS.md — Web Convocatorias Frontend

## 1. Project Context

Ars Electronica is a platform dedicated to discovering, organizing and sharing artistic opportunities.

Its main focus is:

- Electronic arts.
- Multimedia arts.
- Digital arts.
- New media arts.
- Related contemporary artistic practices.

The platform has a Latin American perspective, prioritizing opportunities relevant to artists, researchers and cultural practitioners in the region.

The goal is to build a useful, accessible and sustainable platform, with a strong editorial identity and a carefully designed user experience.

This repository is part of a larger monorepo. This directory contains exclusively the frontend application.

## 2. Technology Stack

The frontend uses:

- Astro
- TypeScript
- HTML
- CSS
- JavaScript (when necessary)

Additional frameworks and dependencies must only be introduced when there is a clear technical justification.

Do not introduce React, Vue or other frontend frameworks by default.

Use Astro's native capabilities whenever possible.

## 3. Architecture Principles

- Prefer simplicity over unnecessary abstraction.
- Build reusable and maintainable components.
- Keep components focused on a single responsibility.
- Separate data structures from presentation.
- Avoid unnecessary client-side JavaScript.
- Prefer server-rendered HTML and static generation when appropriate.
- Follow Astro's Islands Architecture for interactive components.
- Keep the application prepared for future database integration.

Do not overengineer features that are not currently required.

## 4. Astro Conventions

- Use `.astro` components for layouts, pages and reusable UI components.
- Use TypeScript for application logic and data structures.
- Use Astro's file-based routing.
- Use Astro layouts to share common page structures.
- Use dynamic routes for individual opportunity pages.
- Use content collections when their capabilities are appropriate for the project.
- Prefer Astro components over framework components for static content.

Before introducing an integration, evaluate whether Astro already provides a native solution.

## Development

When starting the dev server, use background mode:

```
astro dev --background
```

Manage the background server with `astro dev stop`, `astro dev status`, and `astro dev logs`.

Full documentation: https://docs.astro.build

Consult these guides before working on related tasks:

- [Adding pages, dynamic routes, or middleware](https://docs.astro.build/en/guides/routing/)
- [Working with Astro components](https://docs.astro.build/en/basics/astro-components/)
- [Using React, Vue, Svelte, or other framework components](https://docs.astro.build/en/guides/framework-components/)
- [Adding or managing content](https://docs.astro.build/en/guides/content-collections/)
- [Adding styles or using Tailwind](https://docs.astro.build/en/guides/styling/)
- [Supporting multiple languages](https://docs.astro.build/en/guides/internationalization/)

## 5. Styling Guidelines

Use standard CSS.

- Organize global styles separately from component styles.
- Use CSS variables for design tokens.
- Maintain consistent spacing, typography and color systems.
- Avoid unnecessary CSS frameworks.
- Avoid inline styles unless there is a specific reason.
- Build responsive interfaces from the beginning.
- Prefer fluid and flexible layouts.
- Use semantic HTML.

The visual identity should feel editorial, contemporary and connected to the fields of electronic and multimedia arts.

Avoid generic SaaS templates and conventional corporate aesthetics.

Visual decisions should support the platform's identity and usability.

## 6. Responsive Design

All components and pages must work properly on:

- Desktop.
- Laptop.
- Tablet.
- Mobile.

Do not treat mobile responsiveness as a final optimization.

Consider responsive behavior during initial component development.

## 7. Accessibility

Follow basic accessibility best practices:

- Use semantic HTML.
- Provide accessible labels for interactive elements.
- Maintain sufficient color contrast.
- Support keyboard navigation.
- Use appropriate heading hierarchy.
- Provide alternative text for meaningful images.
- Avoid relying exclusively on color to communicate information.

## 8. SEO

SEO is an important requirement for this project.

Consider:

- Semantic HTML.
- Descriptive page titles.
- Meta descriptions.
- Canonical URLs when appropriate.
- Open Graph metadata.
- Sitemap generation.
- Robots configuration.
- Structured data when appropriate.
- Descriptive and stable URLs.

Individual opportunity pages must be indexable by search engines.

## 9. Data Management

During initial development, use local mock data.

Keep data structures independent from presentation components.

Define reusable TypeScript types for the main entities.

The main entity is an Opportunity.

Its data model will evolve, but should eventually accommodate:

- Title.
- Slug.
- Description.
- Organization.
- Country.
- Location.
- Categories.
- Opportunity type.
- Publication date.
- Application deadline.
- External application URL.
- Source URL.

Do not hardcode opportunity information directly into reusable UI components.

Future data integration will use Supabase and its PostgreSQL database.

Do not implement database integration until explicitly requested.

Never expose private credentials or service role keys in client-side code.

## 10. Performance

- Minimize unnecessary JavaScript.
- Optimize images.
- Avoid unnecessary dependencies.
- Use lazy loading where appropriate.
- Prefer native browser functionality.
- Keep pages lightweight and fast.

Performance should be considered throughout development.

## 11. Development Workflow

Before implementing a significant feature:

1. Inspect the existing project structure.
2. Understand the relevant components and dependencies.
3. Propose an implementation plan.
4. Explain important technical decisions.
5. Wait for approval when the implementation involves significant architectural changes.

During implementation:

- Work incrementally.
- Modify only the files necessary for the task.
- Reuse existing components and conventions.
- Avoid duplicating functionality.
- Do not rewrite working code without justification.

After implementation:

- Run relevant checks.
- Verify that the application builds successfully.
- Identify any remaining issues.
- Summarize the changes.

## 12. Dependencies

Before installing a new dependency:

1. Check whether the functionality can be implemented natively.
2. Evaluate the maintenance status of the package.
3. Consider its impact on bundle size.
4. Explain why it is necessary.

Do not install dependencies without a clear reason.

## 13. Communication

The developer is learning Astro, TypeScript and modern frontend development while building this project.

Do not treat the developer as someone who only wants generated code.

When implementing something:

- Explain relevant technical concepts.
- Clarify unfamiliar Astro patterns.
- Explain architectural trade-offs.
- Identify potential problems.
- Recommend simpler alternatives when appropriate.

Prefer educational explanations without overwhelming the developer with unnecessary details.

Respond in Spanish unless explicitly requested otherwise. Write all the code in english.

## 14. Important Constraints

- Do not modify files outside `/frontend` unless explicitly authorized.
- Do not modify the scraper.
- Do not implement backend functionality independently.
- Do not introduce architectural changes without discussing them first.
- Do not assume that future requirements need to be implemented now.

The objective is to build a reliable, maintainable and scalable frontend without unnecessary complexity.