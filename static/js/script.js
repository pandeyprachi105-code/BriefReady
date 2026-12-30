// ==========================================
// BRIEFREADY - FRONTEND JAVASCRIPT
// ==========================================

document.addEventListener("DOMContentLoaded", () => {

    // DOM ELEMENTS

    const analyzeForm = document.getElementById("analyzeForm");
    const projectRequest = document.getElementById("projectRequest");
    const analyzeButton = document.getElementById("analyzeButton");
    const clearButton = document.getElementById("clearButton");

    const characterCount = document.getElementById("characterCount");
    const errorBox = document.getElementById("errorBox");
    const loading = document.getElementById("loading");

    const results = document.getElementById("results");

    const projectTitle = document.getElementById("projectTitle");
    const summaryText = document.getElementById("summaryText");

    const confirmedList = document.getElementById("confirmedList");
    const unclearList = document.getElementById("unclearList");
    const missingList = document.getElementById("missingList");
    const ambiguousList = document.getElementById("ambiguousList");

    const briefEditor = document.getElementById("briefEditor");
    const checklistList = document.getElementById("checklistList");
    const questionsList = document.getElementById("questionsList");

    const originalRequestDisplay =
        document.getElementById("originalRequestDisplay");

    const newAnalysisButton =
        document.getElementById("newAnalysisButton");

    const copyBriefButton =
        document.getElementById("copyBriefButton");

    const copyQuestionsButton =
        document.getElementById("copyQuestionsButton");


    // CHARACTER COUNTER

    projectRequest.addEventListener("input", () => {

        characterCount.textContent =
            `${projectRequest.value.length} / 12000 characters`;

    });


    // CLEAR INPUT

    clearButton.addEventListener("click", () => {

        projectRequest.value = "";

        characterCount.textContent = "0 / 12000 characters";

        hideError();

        projectRequest.focus();

    });


    // ERROR HANDLING

    function showError(message) {

        errorBox.textContent = message;

        errorBox.hidden = false;

    }

    function hideError() {

        errorBox.textContent = "";

        errorBox.hidden = true;

    }


    // LOADING STATE

    function setLoading(isLoading) {

        loading.hidden = !isLoading;

        analyzeButton.disabled = isLoading;

        analyzeButton.textContent = isLoading
            ? "Analysing..."
            : "Analyse Project Request →";

    }


    // SAFE ELEMENT CREATION

    function createElement(tag, className, text) {

        const element = document.createElement(tag);

        if (className) {
            element.className = className;
        }

        if (text !== undefined) {
            element.textContent = text;
        }

        return element;

    }


    // CREATE EMPTY STATE

    function createEmptyState(container, message) {

        container.replaceChildren(
            createElement("p", "empty-message", message)
        );

    }


    // REQUIREMENT CARD

    function createRequirementItem(item) {

        const card = createElement("div", "requirement-item");

        const title = createElement(
            "strong",
            "requirement-title",
            item.requirement || "Unnamed requirement"
        );

        const category = createElement(
            "span",
            "requirement-category",
            item.category || "Other"
        );

        const explanation = createElement(
            "p",
            "requirement-explanation",
            item.explanation || ""
        );

        card.append(title, category, explanation);

        if (item.source_quote) {

            const quote = createElement(
                "blockquote",
                "source-quote",
                `"${item.source_quote}"`
            );

            card.appendChild(quote);

        }

        return card;

    }


    // DISPLAY REQUIREMENTS

    function displayRequirements(requirements) {

        const confirmed = requirements.filter(
            item => item.status?.toLowerCase() === "confirmed"
        );

        const unclear = requirements.filter(
            item => item.status?.toLowerCase() === "unclear"
        );


        confirmedList.replaceChildren();

        unclearList.replaceChildren();


        if (confirmed.length === 0) {

            createEmptyState(
                confirmedList,
                "No confirmed requirements identified."
            );

        } else {

            confirmed.forEach(item => {

                confirmedList.appendChild(
                    createRequirementItem(item)
                );

            });

        }


        if (unclear.length === 0) {

            createEmptyState(
                unclearList,
                "No unclear requirements identified."
            );

        } else {

            unclear.forEach(item => {

                unclearList.appendChild(
                    createRequirementItem(item)
                );

            });

        }

    }


    // DISPLAY MISSING INFORMATION

    function displayMissingInformation(items) {

        missingList.replaceChildren();

        if (!items.length) {

            createEmptyState(
                missingList,
                "No missing information identified."
            );

            return;

        }

        items.forEach(item => {

            const card = createElement("div", "information-item");

            card.appendChild(
                createElement(
                    "strong",
                    "information-title",
                    item.field || "Unspecified information"
                )
            );

            card.appendChild(
                createElement(
                    "p",
                    "information-explanation",
                    item.explanation || ""
                )
            );

            missingList.appendChild(card);

        });

    }


    // DISPLAY AMBIGUOUS TERMS

    function displayAmbiguousTerms(items) {

        ambiguousList.replaceChildren();

        if (!items.length) {

            createEmptyState(
                ambiguousList,
                "No ambiguous terms identified."
            );

            return;

        }

        items.forEach(item => {

            const card = createElement("div", "ambiguous-item");

            card.appendChild(
                createElement(
                    "strong",
                    "ambiguous-term",
                    item.term || "Unspecified term"
                )
            );

            card.appendChild(
                createElement(
                    "p",
                    "information-explanation",
                    item.explanation || ""
                )
            );

            if (item.source_quote) {

                card.appendChild(
                    createElement(
                        "blockquote",
                        "source-quote",
                        `"${item.source_quote}"`
                    )
                );

            }

            ambiguousList.appendChild(card);

        });

    }


    // GENERATE PROJECT BRIEF TEXT

    function generateBriefText(brief, title, summary) {

        const sections = [

            `PROJECT TITLE\n${title || "To be confirmed"}`,

            `PROJECT OVERVIEW\n${brief.project_overview || summary || "To be confirmed"}`,

            `CONFIRMED DELIVERABLES\n${formatArray(brief.deliverables)}`,

            `CONFIRMED FEATURES\n${formatArray(brief.features)}`,

            `CONSTRAINTS\n${formatArray(brief.constraints)}`,

            `DEADLINE\n${brief.deadline || "To be confirmed"}`,

            `RESPONSIBILITIES\n${formatArray(brief.responsibilities)}`,

            `ACCEPTANCE CRITERIA\n${formatArray(brief.acceptance_criteria)}`

        ];

        return sections.join("\n\n");

    }


    function formatArray(items) {

        if (!Array.isArray(items) || items.length === 0) {

            return "- To be confirmed";

        }

        return items.map(item => `- ${item}`).join("\n");

    }


    // DISPLAY CHECKLIST

    function displayChecklist(items) {

        checklistList.replaceChildren();

        if (!items.length) {

            createEmptyState(
                checklistList,
                "No confirmed deliverables available."
            );

            return;

        }

        items.forEach(item => {

            const label = createElement("label", "checklist-item");

            const checkbox = document.createElement("input");

            checkbox.type = "checkbox";

            checkbox.checked =
                item.status?.toLowerCase() === "completed";

            const task = createElement(
                "span",
                "checklist-task",
                item.task || "Unnamed task"
            );

            label.append(checkbox, task);

            checkbox.addEventListener("change", () => {

                task.style.textDecoration =
                    checkbox.checked ? "line-through" : "none";

            });

            task.style.textDecoration =
                checkbox.checked ? "line-through" : "none";

            checklistList.appendChild(label);

        });

    }


    // DISPLAY CLIENT QUESTIONS

    function displayQuestions(items) {

        questionsList.replaceChildren();

        if (!items.length) {

            createEmptyState(
                questionsList,
                "No clarification questions generated."
            );

            return;

        }

        const priorityOrder = {
            "high": 1,
            "medium": 2,
            "low": 3
        };

        const sortedItems = [...items].sort((a, b) => {

            const priorityA =
                priorityOrder[a.priority?.toLowerCase()] || 4;

            const priorityB =
                priorityOrder[b.priority?.toLowerCase()] || 4;

            return priorityA - priorityB;

        });

        sortedItems.forEach((item, index) => {

            const card = createElement("div", "question-item");

            const heading = createElement(
                "div",
                "question-heading"
            );

            heading.appendChild(
                createElement(
                    "span",
                    "question-number",
                    `Q${index + 1}`
                )
            );

            const priority = createElement(
                "span",
                `priority-badge priority-${(item.priority || "low").toLowerCase()}`,
                item.priority || "Low"
            );

            heading.appendChild(priority);

            card.appendChild(heading);

            card.appendChild(
                createElement(
                    "p",
                    "question-text",
                    item.question || "Question unavailable"
                )
            );

            card.appendChild(
                createElement(
                    "p",
                    "question-reason",
                    item.reason || ""
                )
            );

            questionsList.appendChild(card);

        });

    }


    // DISPLAY COMPLETE ANALYSIS

    function displayAnalysis(data) {

        const analysis = data.analysis;

        if (!analysis || typeof analysis !== "object") {

            throw new Error("Invalid analysis response received.");

        }

        const requirements = Array.isArray(analysis.requirements)
            ? analysis.requirements
            : [];

        const missing = Array.isArray(analysis.missing_information)
            ? analysis.missing_information
            : [];

        const ambiguous = Array.isArray(analysis.ambiguous_terms)
            ? analysis.ambiguous_terms
            : [];

        const checklist = Array.isArray(analysis.checklist)
            ? analysis.checklist
            : [];

        const questions = Array.isArray(analysis.client_questions)
            ? analysis.client_questions
            : [];

        const brief = analysis.project_brief || {};


        // Project information

        projectTitle.textContent =
            analysis.project_title || "Project Analysis";

        summaryText.textContent =
            analysis.summary || "No summary available.";


        // Requirements

        displayRequirements(requirements);

        displayMissingInformation(missing);

        displayAmbiguousTerms(ambiguous);


        // Project brief

        briefEditor.value = generateBriefText(
            brief,
            analysis.project_title,
            analysis.summary
        );


        // Checklist

        displayChecklist(checklist);


        // Questions

        displayQuestions(questions);


        // Original request

        originalRequestDisplay.textContent =
            data.original_request || "";


        // Show results

        results.hidden = false;

        results.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    }


    // FORM SUBMISSION AND API CONNECTION

    analyzeForm.addEventListener("submit", async (event) => {

        event.preventDefault();

        hideError();

        const text = projectRequest.value.trim();

        if (!text) {

            showError("Please enter a project request.");

            return;

        }

        if (text.length < 20) {

            showError(
                "Please provide more project details (at least 20 characters)."
            );

            return;

        }

        if (text.length > 12000) {

            showError(
                "Project request cannot exceed 12,000 characters."
            );

            return;

        }

        setLoading(true);

        try {

            const response = await fetch("/analyze", {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    project_request: text
                })

            });


            const data = await response.json();

            if (!response.ok || !data.success) {

                throw new Error(
                    data.error || "Analysis failed. Please try again."
                );

            }

            displayAnalysis(data);

        }

        catch (error) {

            console.error("BriefReady Error:", error);

            showError(
                error.message ||
                "Unable to connect to the server. Please try again."
            );

        }

        finally {

            setLoading(false);

        }

    });


    // COPY TO CLIPBOARD

    async function copyText(text, button, defaultText) {

        try {

            await navigator.clipboard.writeText(text);

            button.textContent = "Copied!";

            setTimeout(() => {

                button.textContent = defaultText;

            }, 1800);

        }

        catch (error) {

            showError(
                "Unable to copy automatically. Please select and copy the text manually."
            );

        }

    }


    // COPY PROJECT BRIEF

    copyBriefButton.addEventListener("click", () => {

        copyText(
            briefEditor.value,
            copyBriefButton,
            "Copy Brief"
        );

    });


    // COPY CLIENT QUESTIONS

    copyQuestionsButton.addEventListener("click", () => {

        const questions = Array.from(
            questionsList.querySelectorAll(".question-item")
        );

        const text = questions.map((item, index) => {

            const question = item.querySelector(".question-text")?.textContent || "";

            const priority = item.querySelector(".priority-badge")?.textContent || "";

            return `${index + 1}. [${priority}] ${question}`;

        }).join("\n");

        copyText(
            text || "No questions available.",
            copyQuestionsButton,
            "Copy Questions"
        );

    });


    // NEW ANALYSIS

    newAnalysisButton.addEventListener("click", () => {

        projectRequest.value = "";

        characterCount.textContent = "0 / 12000 characters";

        results.hidden = true;

        hideError();

        projectRequest.focus();

        window.scrollTo({
            top: 0,
            behavior: "smooth"
        });

    });

});
const downloadBriefButton = document.getElementById(
    "downloadBriefButton"
);

if (downloadBriefButton) {

    downloadBriefButton.addEventListener("click", async () => {

        const briefEditor = document.getElementById("briefEditor");

        const briefContent = briefEditor.value !== undefined
            ? briefEditor.value
            : briefEditor.innerText;

        const projectTitle =
            document.getElementById("projectTitle").textContent;

        if (!briefContent.trim()) {
            alert("Please generate a project brief first.");
            return;
        }

        try {

            downloadBriefButton.disabled = true;
            downloadBriefButton.textContent = "Generating PDF...";

            const response = await fetch("/download-pdf", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    project_title: projectTitle,
                    brief_content: briefContent
                })
            });

            if (!response.ok) {
                throw new Error("PDF generation failed.");
            }

            const blob = await response.blob();

            const url = window.URL.createObjectURL(blob);

            const link = document.createElement("a");

            link.href = url;
            link.download = "BriefReady_Project_Brief.pdf";

            document.body.appendChild(link);
            link.click();

            link.remove();

            window.URL.revokeObjectURL(url);

        } catch (error) {

            alert("Unable to download PDF. Please try again.");

            console.error(error);

        } finally {

            downloadBriefButton.disabled = false;
            downloadBriefButton.textContent =
                "Download Project Brief (PDF)";
        }
    });
}