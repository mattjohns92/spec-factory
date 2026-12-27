---
name: factory-typescript
description: TypeScript guidance on typing boundaries, narrowing, shared types and avoiding unsafe escapes. Use when writing or changing TypeScript where types are more than trivial, such as API data, shared models or generics. Do not use for plain JavaScript projects.
---

# TypeScript

Follow the project's compiler settings, module style and lint rules. Do not loosen them to make code
compile.

## Boundaries

- Types do not check data at run time. Treat API responses, form input, storage, environment variables
  and parsed JSON as `unknown` and validate them once where they enter, with the project's schema
  library if it has one.
- Derive the type from the schema instead of maintaining both.
- After the boundary, pass the validated type inward and do not check it again everywhere.

## Modelling

- Describe alternatives as a discriminated union with a shared literal field, so impossible
  combinations cannot be written.
- Make `switch` statements over a union exhaustive with a `never` check, so adding a case shows every
  place to update.
- Distinguish absent, `null` and empty deliberately, matching what the API or database returns.
- Prefer literal unions or `as const` objects to new enums unless the project uses enums.
- Keep one definition of a shared type and import it. Derive variants with `Pick`, `Omit` or
  `Partial` when they really follow the original.

## Avoiding false safety

- Do not use `any`, non-null `!`, `as` casts or `@ts-ignore` to silence an error. Narrow with a check.
  If an escape is unavoidable, keep it at one place with the reason; prefer `@ts-expect-error`.
- `satisfies` checks a value against a type without widening it; a cast can
  hide a mismatch.
- Array and record access can be `undefined` even when the type says otherwise, unless
  `noUncheckedIndexedAccess` is on.
- Treat caught errors as `unknown` and check before reading `message`. Without `strict` they are `any`,
  and nothing warns you.
- Use `import type` for types when the project's build requires it.

## Functions and asynchronous code

- Give exported functions explicit parameter and return types; let local values infer.
- Add a generic only when it links two or more positions.
- Await or deliberately handle every promise. `forEach` does not wait for an async callback; use
  `for...of` or `Promise.all` according to whether order and load matter.
- `Promise.all` rejects on the first failure while the rest continue. Use `Promise.allSettled` when
  every result matters.

## Checking

Run the project's typecheck as well as its tests: many test runners and bundlers strip types without
checking them. When a shared type changes, check every package that imports it.
