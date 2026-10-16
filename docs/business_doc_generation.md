# Task: Generate Business Context Documentation for the Fictional Company

## Objective

Inspect the existing operational database generator project and create a set of Markdown documents describing the fictional company represented by its data model.

These documents will become part of the business knowledge available to a BI agent that answers questions and supports business decisions for a small Chilean retail business specializing in computer components and electronics.

The company is fictional, but it must be treated as a real, internally consistent business. The operational database generator produces data for this same company over time. New periods, such as 2027, may be generated and integrated into an existing BI system without changing the company's identity or business context.

The documentation must therefore describe the company and its operations, not the synthetic-data generation process.

## 1. Inspect the project before writing

Inspect the repository to understand:

- The operational database schema, tables, columns, relationships, constraints, and relevant enumerations.
- The code and configuration that define the company's operational entities and processes.
- The product catalog and product classification, if present.
- How sales, orders, shipments, purchases, suppliers, and inventory are represented, where applicable.
- The meaning of operational states and the relationships between the relevant entities.
- Any explicit business rules implemented by the application or generator.
- Existing documentation, naming conventions, and the repository's directory structure.

Use the actual implementation as the source of truth. Do not infer business facts solely from table names when the implementation provides more precise evidence.

Do not modify the generator, database schema, application code, or existing unrelated documentation.

## 2. Documentation to create

First inspect the repository and propose the appropriate location for these documents. Prefer an existing, suitable documentation directory if one already exists; otherwise, propose `docs/company-context/`.

Create only documents supported by the actual model and implementation.

### A. `company-profile.md`

Create a factual draft describing the fictional company.

Include, where supported:

- Its commercial activity and general business scope.
- The products and services it offers.
- How it sells and distributes its products.
- The principal operational activities represented by the system.
- Other characteristics that help a manager or employee understand the company.

This is a draft of the company's profile, not its mission, vision, or strategic objectives. Those will be defined separately.

Do not invent a company name, location, size, sales channels, customer segments, organizational structure, or other facts that cannot be established from the available implementation. If a detail is unknown, omit it or explicitly mark it as requiring a business decision.

### B. `products-and-services.md`

Create this document only if the product catalog or service model contains enough meaningful information to justify a separate document.

Explain the kinds of products or services the company offers, using terminology understandable to a business user.

Describe product families and commercial distinctions only when supported by the actual model. Do not produce a technical catalog of database columns, enumeration values, or internal identifiers.

If this information is small enough to fit naturally in `company-profile.md`, do not create a redundant document.

### C. `sales-and-order-management.md`

Create this document if the model represents sales, orders, or related commercial processes.

Explain the operational sales process from a business perspective, including relevant stages, order states, shipment handling, cancellations, and returns when represented.

Clarify distinctions that matter when understanding sales performance. For example, distinguish a registered order from a completed sale if the implementation supports that distinction.

Do not invent procedures, policies, or state transitions that are not supported by the implementation.

### D. `purchasing-and-suppliers.md`

Create this document only if the model represents purchasing, suppliers, or procurement-related activities.

Explain the role of suppliers and how purchasing and receipt of merchandise are represented in the company's operations.

Include operational distinctions relevant to understanding purchasing activity, but do not invent supplier agreements, payment terms, lead times, approval processes, or procurement policies.

### E. `inventory-management.md`

Create this document only if the model represents inventory or stock movements.

Explain what inventory represents in the company's operations and how relevant movements, receipts, sales, adjustments, or stock states are handled when supported.

Use business terminology. Do not invent reorder policies, safety-stock thresholds, warehouse procedures, or other management rules that the implementation does not establish.

## 3. Writing principles

All documents must be written in Spanish, using clear, natural language suitable for the owner, manager, sales staff, purchasing staff, or other employees of a small business without a specialized data, analytics, or BI department.

The documentation should answer questions such as:

- What does this company do?
- What does it sell?
- How do its commercial operations work?
- What does a particular operational process mean for the business?
- What distinctions should a manager understand when reviewing business performance?

Follow these principles:

1. **Business-oriented language.** Explain the business meaning of processes and concepts. Avoid writing database documentation disguised as business documentation.
2. **Evidence-based content.** Every factual claim about existing operations must be supported by the inspected code, schema, or configuration.
3. **No invented policies.** Do not turn implementation details into unsupported claims about how a real business would normally operate.
4. **No generator internals.** Do not document synthetic-data distributions, random seeds, generation ranges, probabilities, artificial seasonality, fixture-generation logic, or other mechanisms used to create the data.
5. **No synthetic-data disclosure.** These documents are intended to represent the company's business knowledge. Do not tell the BI agent that the data is synthetic or explain how it was generated.
6. **No premature BI documentation.** Do not define KPI formulas, analytical procedures, anomaly-detection methods, reporting standards, or instructions for using the BI agent. These will be documented separately.
7. **No technical duplication.** Do not reproduce the full schema, enumerate database columns, create a categorical-values reference, or duplicate technical metadata already available through the BI system's data-integration tools.
8. **No invented company identity.** Do not make strategic decisions on behalf of the company. Mission, vision, values, business model, and strategic objectives will be defined separately. You may describe observable commercial activities but must not confuse them with formally established business policies.
9. **Consistency.** Documents must agree with each other and use the same terminology for the same business concepts.
10. **Conciseness.** Include enough detail to provide useful context, but avoid padding documents with generic descriptions of retail businesses or electronics stores.

## 4. Handling uncertainty

Only include facts explicitly supported by the inspected implementation.

When a relevant business detail cannot be verified:

- Do not guess.
- Omit the detail if it is not essential.
- If it is important for understanding the company, mark it as requiring confirmation in a separate implementation summary, not as an established fact in the business documentation.

Do not fill gaps with industry conventions or assumptions about typical Chilean SMEs.

Distinguish carefully between an operational behavior implemented by the system and a formal company policy. For example, a system that records a shipment status does not necessarily establish a company-wide shipping policy.

## 5. Document boundaries

Use the following boundaries to avoid duplication:

- `company-profile.md` describes the company at a high level.
- `products-and-services.md` describes its commercial offering only when the additional detail is warranted.
- `sales-and-order-management.md` explains the sales process.
- `purchasing-and-suppliers.md` explains procurement-related operations.
- `inventory-management.md` explains inventory-related operations.

Do not create additional files unless the repository reveals a compelling reason. If the information fits naturally in an existing document, consolidate it instead.

The following are explicitly out of scope:

- `categorical-values.md`
- `data-domain-reference.md`
- `operational-workflows.md` as a separate document
- `business-rules.md` as a separate document
- `synthetic-data-characteristics.md`
- `data-limitations.md` intended to pre-disclose analytical limitations to the BI agent
- KPI definitions or interpretations
- BI guidelines, skills, or agent instructions

Operational rules and process details should be incorporated into the relevant business document when they are meaningful to a business user.

## 6. Directory and repository requirements

Before creating files:

1. Inspect the existing documentation structure and conventions.
2. Identify the appropriate destination directory.
3. Report the proposed file list and destination.
4. If repository conventions do not establish an obvious location, use `docs/company-context/` unless doing so would conflict with the project's structure.

Keep the changes limited to the requested documentation.

Do not introduce dependencies, code changes, configuration changes, or unrelated refactoring.

## 7. Validation

After writing the documents:

- Verify that every factual statement is supported by the implementation.
- Check that no generator internals or synthetic-data characteristics are disclosed.
- Check for contradictions between documents.
- Remove redundant documents or content.
- Ensure all documents are written in Spanish and are understandable to a non-technical business user.
- Verify that conditional documents were created only when justified by the model.

## 8. Final response

Summarize:

1. The files created and their purpose.
2. The repository evidence used to establish the company's operational context.
3. Important business details that could not be verified and therefore require a later decision.
4. Any documents omitted because the model did not justify them.
5. Any inconsistencies or ambiguities found in the implementation that prevented reliable documentation.

Do not silently invent answers to unresolved questions. The goal is to produce a coherent, factual starting point for the company's business documentation, ready to be reconciled with its separately defined mission, vision, business model, and strategic objectives.