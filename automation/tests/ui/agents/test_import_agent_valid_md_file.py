"""Import a valid, hand-authored agent .md file — agent appears in the
list with correct config (ELITEA-1901).

Writes a plain, hand-authored ``.md`` fixture (NOT exported from the app —
that is the whole point of this case versus its round-trip siblings
ELITEA-1795/1902) with a minimal YAML frontmatter (``name``/``description``/
``model``) and instructions as the markdown BODY below the closing ``---``,
imports it via the Agents list "Import" button, and asserts: the "Import
parameters" preview dialog shows the entity card; confirming produces a
``201 Created`` and an "Import Complete" dialog listing the new agent;
re-opening the Agents dashboard shows a card with the correct name; and the
imported agent's detail page shows Name, Description, Instructions, and
Model all matching the source file verbatim.

No product defect found. One case-text imprecision found (not a product
defect): the case's Test Data row lists ``instructions`` alongside the
frontmatter keys, but the live product requires it as the markdown body
instead — filed as CLARIFICATION EliteaAI/elitea-testing-public#628 (AFS §
Known Defects). One pre-existing, unrelated React dev-mode console warning
(``validateDOMNesting`` on the Import-Complete dialog's Tooltip) fires on
every successful import — filtered out of the zero-console-errors assertion
rather than asserted against (mirrors ELITEA-1902's
``_KNOWN_NONBLOCKING_CONSOLE_SUBSTRING`` pattern).

Model derived from the live catalog (repair 2026-09-09, board #2083 —
triage class D, environment/data): the fixture's ``model:`` value and the
expected Model-selector display name are read at run time from the project's
own model catalog (``GET /configurations/models/{project_id}``), never
hardcoded. The spec previously planted ``settings.default_model_name``
("gpt-5.2") and expected "GPT-5.2"; the DEV LLM catalog no longer offers
that model, so the import wizard took its documented fallback and configured
``items[0]`` instead — a SILENT substitution (no toast, no error;
EliteaAI/EliteaUI ``importWizardModels.helpers.js:4-13``). The product is
correct; the fixture data was stale. The derived model is deliberately
``items[1]``, NOT ``items[0]``: ``items[0]`` is exactly what the fallback
produces, so expecting it would let a genuinely broken carry-through pass.
See AFS § Adjustment.

Environment independence (repair 2026-08-27, board #1813): Step 1 asserts
that the dashboard LOADED, never that it holds content. It previously
required at least one pre-existing agent card — an assumption the TMS case
never makes — which went red on dev.elitea.ai, where the shard user
genuinely owns zero agents and the product correctly rendered its "No agents
yet" empty state. See AFS § Environment Independence.

Spec: test-specs/agents/l2_import-valid-agent-md-file-correct-config_ELITEA-1901.md
"""

import logging
import uuid

import allure
import pytest
from pages.agent_detail_page import AgentDetailPage
from pages.agents_list_page import AgentsListPage
from playwright.sync_api import expect

pytestmark = [pytest.mark.ui, pytest.mark.agents, pytest.mark.new_verified]

UI_ELEMENT_TIMEOUT = 10_000
NAVIGATION_TIMEOUT = 15_000
IMPORT_TIMEOUT = 15_000

logger = logging.getLogger("elitea.tests.agents")

DESC_MARKER = "ELITEA_1901_DESC_MARKER"
INSTR_MARKER = "ELITEA_1901_INSTR_MARKER"

# Known, pre-existing, unrelated React dev-mode DOM-nesting warning that
# fires on every successful Import Complete dialog render (AFS § Known
# Defects, already tracked at EliteaAI/elitea-testing-public#570) — not
# specific to this case. Filtered out of the zero-console-errors assertion
# rather than asserted against, mirroring
# test_import_agent_zip_nested_agent_dependencies.py's
# ``_KNOWN_NONBLOCKING_CONSOLE_SUBSTRING`` pattern.
_KNOWN_NONBLOCKING_CONSOLE_SUBSTRING = "validateDOMNesting"

# The fixture's model is derived from the project's LIVE catalog at run time
# (see _pick_fixture_model below), never hardcoded — a literal goes stale the
# moment the platform rotates its LLM offering, and the import wizard swallows
# an unknown model name silently (board #2083, AFS § Adjustment).
#
# items[1] is chosen ON PURPOSE. The wizard's fallback for an unrecognised
# model is items[0] (EliteaAI/EliteaUI
# src/[fsd]/entities/import-wizard/lib/helpers/importWizardModels.helpers.js:12
# — `modelsList[0]?.name || ''`), so asserting items[0] would be satisfied by
# the fallback itself and could no longer distinguish a working carry-through
# from a broken one.
_FIXTURE_MODEL_CATALOG_INDEX = 1


def _pick_fixture_model(credential_api) -> tuple[str, str]:
    """Return ``(api_name, rendered_display_name)`` for the model to plant in
    the import fixture, derived from the project's LIVE catalog.

    The catalog read is the oracle, not a substitution: it is the exact
    endpoint the import wizard itself consumes
    (``GET /configurations/models/{project_id}?include_shared=true`` —
    ``IWModalContent.jsx`` -> ``rematchModels``), so the values below are
    produced by the system, and the agent's resulting configuration is still
    produced entirely by the product.

    Two field names, deliberately different:

    * the fixture frontmatter's ``model:`` key takes the API **``name``**,
      because the wizard matches ``m.name === model_name``;
    * the Model selector renders **``display_name``** (falling back to
      ``name``) — ``LLMModelSelector.jsx:110,199``.

    That split is why the distinguishability of ``items[1]`` from the
    fallback is guarded on BOTH fields — **guard on the field the product
    compares, not only the field the test reads.** With
    ``include_shared=true`` the catalog can hold two entries sharing a
    ``name`` across projects (the product anticipates exactly this: the UI
    synthesises a composite ``id: ${project_id}_${name}`` —
    ``src/api/configurations.js:439-442``), so a display-only guard would
    not notice a case where the fallback stores the very value a working
    carry-through stores.
    """
    catalog = credential_api.list_models(include_shared=True)
    models = catalog.get("items", [])

    assert len(models) >= 2, (
        "Import carry-through cannot be distinguished from the product's "
        "items[0] fallback with fewer than 2 models in the project catalog "
        f"(got {len(models)}). This is an environment limitation, not a "
        "product defect — the case needs a project offering at least two "
        "models."
    )

    chosen = models[_FIXTURE_MODEL_CATALOG_INDEX]
    chosen_display = chosen.get("display_name") or chosen["name"]
    fallback_display = models[0].get("display_name") or models[0]["name"]

    # Guard 1 — on the field the PRODUCT compares (`m.name === model_name`).
    assert chosen["name"] != models[0]["name"], (
        "The chosen catalog model shares its API name with the wizard's "
        f"items[0] fallback ({chosen['name']!r}) — the fallback would store "
        "the same value a working carry-through does. Environment "
        "limitation, not a product defect."
    )

    # Guard 2 — on the field the TEST reads (the rendered selector text).
    assert chosen_display != fallback_display, (
        "The chosen catalog model renders identically to the wizard's "
        f"items[0] fallback ({chosen_display!r}) — the Model assertion could "
        "not tell a working carry-through from the fallback. Environment "
        "limitation, not a product defect."
    )

    return chosen["name"], chosen_display


class TestImportAgentValidMdFile:
    """Import a valid, hand-authored agent .md file (ELITEA-1901, l2)."""

    @pytest.mark.tms("ELITEA-1901")
    @allure.issue(
        "https://github.com/EliteaAI/onetest-ai-tm-Elitea/blob/main/tests/automated-full-regression-ui/agents/ELITEA-1901_import-valid-agent-md-file-appears-in-list-with-correct-config.md",
        "onetest-ai Test Case link",
    )
    @pytest.mark.p1
    @pytest.mark.regression
    def test_import_agent_valid_md_file(
        self, page, agent_api, credential_api, tmp_path,
    ):
        """Import a hand-authored (not app-exported) ``.md`` file and verify
        the resulting Agent's Name/Description/Instructions/Model all match
        the source file verbatim.

        The fixture's ``model:`` value is derived at run time from the
        project's live model catalog (``credential_api.list_models()`` —
        the same ``GET /configurations/models/{project_id}`` the import
        wizard itself reads), never hardcoded: an unknown model name is
        silently replaced by the wizard's ``items[0]`` fallback, so a stale
        literal turns this assertion into a false red (board #2083). The
        catalog is used as an ORACLE only — the imported agent's Model is
        still produced entirely by the product.

        Steps (AFS
        test-specs/agents/l2_import-valid-agent-md-file-correct-config_ELITEA-1901.md):
        1. Navigate to the Agents dashboard; verify the ``Agents`` header,
           the Import button, and that the list region settled into a
           terminal, non-error state (cards OR the "No agents yet" empty
           state). Makes no claim about pre-existing agents — zero is a
           valid environment (AFS § Environment Independence).
        2. Click the Import button and select the hand-authored ``.md``
           fixture; verify the "Import parameters" preview dialog opens.
        3. Verify the dialog shows an entity card for the agent (name
           matches the fixture verbatim).
        4. Confirm the dialog's Import button; verify the "Import Complete"
           success dialog lists the new agent, backed by a
           ``201 Created`` on the import_wizard endpoint.
        5. Click "Got it"; verify auto-navigation to the new Agent's detail
           page, then re-open the Agents dashboard and verify a card with
           the correct name.
        6. Open the imported agent; verify Name, Description, Instructions,
           and Model all match the source file verbatim.
        """
        fixture_model_name, expected_model_display = _pick_fixture_model(credential_api)
        logger.info(
            "Fixture model derived from live catalog — name=%r display=%r",
            fixture_model_name, expected_model_display,
        )

        unique_suffix = uuid.uuid4().hex[:8]
        agent_name = f"el-1901-import-{unique_suffix}"
        agent_description = (
            "Externally-authored agent for ELITEA-1901 import verification. "
            f"{DESC_MARKER} must appear verbatim."
        )
        agent_instructions = (
            f"You are {agent_name}, a hand-authored test agent for ELITEA-1901. "
            f"This exact instruction sentence {INSTR_MARKER} must appear "
            "verbatim in the imported Agent."
        )

        # Critical fixture-shape finding (AFS § Test Data, CLARIFICATION
        # EliteaAI/elitea-testing-public#628): ``instructions`` MUST be the
        # markdown BODY below the closing '---', NOT a frontmatter key —
        # putting it in frontmatter silently produces an empty Instructions
        # field on import. Mirrors the app's own export shape
        # (test_export_agent_no_nested_dependencies.py: ``parts[2].strip()``
        # is the Agent's instructions).
        fixture_content = (
            "---\n"
            f"name: {agent_name}\n"
            f"description: {agent_description}\n"
            f"model: {fixture_model_name}\n"
            "---\n"
            f"{agent_instructions}\n"
        )
        fixture_path = tmp_path / f"{agent_name}.md"
        fixture_path.write_text(fixture_content, encoding="utf-8")

        imported_agent_id = None

        # Registered before Step 1 (not inside it) so the zero-console-errors
        # assertion genuinely covers the FULL flow — dashboard load included,
        # not just upload-onward (mirrors ELITEA-1902's registration point).
        console_messages = []
        page.on(
            "console",
            lambda msg: console_messages.append(msg) if msg.type == "error" else None,
        )

        try:
            with allure.step(
                "Step 1 — Navigate to the Agents dashboard; verify the header, "
                "the '+ Add' button (Import entry point), and that the list "
                "region settled"
            ):
                agents_list_page = AgentsListPage(page)
                agents_list_page.navigate()
                # (a) We are on the Agents dashboard — not a redirect, an
                # error page, or a still-blank shell. Retrying expect(), not
                # a one-shot is_visible(), so a slow deployed env can't race.
                expect(agents_list_page.page_header).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT,
                )
                expect(agents_list_page.page_header).to_have_text(
                    "Agents", timeout=UI_ELEMENT_TIMEOUT,
                )
                # (b) The Import entry point Step 2 acts on. "Import" is now an
                # item inside the "+ Add" dropdown (exists only once the menu
                # is open), so the visible control is the "+ Add" button; Step 2's
                # import_agent() opens the menu and waits for the Import item.
                expect(agents_list_page.agents_add_button).to_be_visible(
                    timeout=UI_ELEMENT_TIMEOUT,
                )
                # (c) The list finished loading WITHOUT error: either agent
                # cards or the "No agents yet" empty state. Deliberately NOT
                # "at least one pre-existing card" — that was a test-invented
                # environment assumption the TMS case never asks for, and it
                # is what turned this spec red on dev.elitea.ai, whose shard
                # user genuinely owns zero agents (AFS § Environment
                # Independence, board #1813). Card rendering is still proven
                # at Step 5, on an agent this test itself imported.
                agents_list_page.wait_for_list_settled(timeout=UI_ELEMENT_TIMEOUT)

            with allure.step(
                "Step 2 — Click the Import button and select the "
                "hand-authored .md fixture; verify the 'Import parameters' "
                "preview dialog opens"
            ):
                # import_agent() performs the click + file-chooser handling
                # in one call; a successfully-rendered "Import parameters"
                # dialog (asserted inside the method) is the observable
                # proof that the native file chooser opened and accepted
                # the file (mirrors ELITEA-1795's Step 2 justification).
                agents_list_page.import_agent(str(fixture_path), timeout=IMPORT_TIMEOUT)
                assert agents_list_page.import_preview_dialog.is_visible(), (
                    "Import parameters dialog should be visible after "
                    "selecting the hand-authored .md fixture"
                )

            with allure.step(
                "Step 3 — Verify the dialog shows an entity card for the "
                "agent (name matches the fixture verbatim)"
            ):
                assert agents_list_page.import_preview_name.is_visible(), (
                    "Import dialog should preview the fixture Agent's name"
                )
                assert agents_list_page.import_preview_name.text_content() == agent_name, (
                    "Import dialog's Main-entity name preview should show "
                    "the fixture's name verbatim"
                )

            with allure.step(
                "Step 4 — Confirm the dialog's Import button; verify the "
                "'Import Complete' success dialog lists the new agent, "
                "backed by a 201 Created on the import_wizard endpoint"
            ):
                with page.expect_response(
                    lambda r: (
                        "/elitea_core/import_wizard/prompt_lib/" in r.url
                        and r.request.method == "POST"
                    ),
                    timeout=IMPORT_TIMEOUT,
                ) as import_response_info:
                    agents_list_page.confirm_agent_import(timeout=IMPORT_TIMEOUT)

                assert import_response_info.value.status == 201, (
                    "Import wizard POST should return 201 Created, got: "
                    f"{import_response_info.value.status}"
                )
                assert agents_list_page.import_complete_dialog.is_visible(), (
                    "Success dialog should be visible after confirming the import"
                )
                assert agent_name in agents_list_page.import_complete_agents_list.text_content(), (
                    "Success dialog's Agents list should include the "
                    "imported Agent's name — confirming a new Agent entity "
                    "was created"
                )

            with allure.step(
                "Step 5 — Click 'Got it'; verify auto-navigation to the new "
                "Agent's detail page, then re-open the Agents dashboard and "
                "verify a card with the correct name"
            ):
                imported_agent_id = agents_list_page.confirm_import_complete(
                    timeout=NAVIGATION_TIMEOUT,
                )
                detail_page = AgentDetailPage(page)
                detail_page.verify_on_detail_page(expected_agent_id=imported_agent_id)
                logger.info("Imported agent created — id=%d", imported_agent_id)

                agents_list_page.navigate()
                assert agent_name in agents_list_page.get_agent_card_names(), (
                    f"Agents dashboard should show a card named {agent_name!r} "
                    "after re-opening the list post-import"
                )

            with allure.step(
                "Step 6 — Open the imported agent; verify Name, "
                "Description, Instructions, and Model all match the source "
                "file verbatim"
            ):
                detail_page.navigate(imported_agent_id)

                assert detail_page.get_name() == agent_name, (
                    "Imported agent's Name field should match the fixture's "
                    "name verbatim"
                )
                imported_description = detail_page.get_description()
                assert DESC_MARKER in imported_description, (
                    f"Imported agent's Description should contain the "
                    f"planted marker {DESC_MARKER!r} verbatim, got: "
                    f"{imported_description!r}"
                )
                assert imported_description == agent_description, (
                    "Imported agent's Description field should match the "
                    "fixture's description verbatim"
                )
                imported_instructions = detail_page.get_instructions()
                assert INSTR_MARKER in imported_instructions, (
                    f"Imported agent's Instructions should contain the "
                    f"planted marker {INSTR_MARKER!r} verbatim, got: "
                    f"{imported_instructions!r}"
                )
                assert imported_instructions == agent_instructions, (
                    "Imported agent's Instructions field should match the "
                    "fixture's markdown body verbatim (not empty — the "
                    "instructions-as-body fixture shape, per CLARIFICATION "
                    "#628)"
                )

                # Axis 2 addition — Model is part of an Agent's config just
                # as much as Name/Description/Instructions (AFS Axis 2).
                selected_model = detail_page.get_selected_model_name()
                assert selected_model == expected_model_display, (
                    "Imported agent's Model selector should reflect the "
                    f"fixture's model ({fixture_model_name!r}), expected "
                    f"{expected_model_display!r}, got: {selected_model!r} — "
                    "a mismatch here means the import wizard did not carry "
                    "the file's model through (its silent items[0] fallback)"
                )

                # Axis 2 addition — zero (unfiltered) console errors across
                # the entire upload -> preview -> confirm -> navigate flow.
                real_console_errors = [
                    m.text for m in console_messages
                    if _KNOWN_NONBLOCKING_CONSOLE_SUBSTRING not in m.text
                ]
                assert not real_console_errors, (
                    "Expected no (unfiltered) console errors during the "
                    f"import flow, got: {real_console_errors!r}"
                )

        finally:
            # Cleanup per AFS: delete the imported agent (mirrors
            # ELITEA-1794/1795/1894/1902's cleanup pattern). The fixture
            # .md file lives under pytest's tmp_path and is auto-cleaned —
            # no manual removal needed.
            if imported_agent_id is not None:
                try:
                    agent_api.delete_agent(imported_agent_id)
                    logger.info(
                        "Cleanup: deleted imported agent id=%d", imported_agent_id,
                    )
                except Exception as exc:
                    logger.warning(
                        "Cleanup: failed to delete imported agent id=%s: %s",
                        imported_agent_id, exc,
                    )
