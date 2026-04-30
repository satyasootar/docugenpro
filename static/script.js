document.addEventListener('DOMContentLoaded', () => {
    const jsonInputs = {
        '2marks': document.getElementById('json-2marks'),
        '6marks': document.getElementById('json-6marks'),
        '16marks': document.getElementById('json-16marks')
    };
    
    const errors = {
        '2marks': document.getElementById('err-2marks'),
        '6marks': document.getElementById('err-6marks'),
        '16marks': document.getElementById('err-16marks')
    };

    const fontSizeSlider = document.getElementById('font-size');
    const fontSizeVal = document.getElementById('font-size-val');
    const previewContainer = document.getElementById('preview-container');
    const colRadios = document.getElementsByName('columns');
    const generateBtn = document.getElementById('generate-btn');
    const btnText = document.querySelector('.btn-text');
    const loader = document.querySelector('.loader');

    let parsedData = {
        q2marks: [],
        q6marks: [],
        q16marks: []
    };

    // Initialize formatting
    let currentFontSize = 12;
    let currentColumns = 1;

    // Listeners for JSON Input
    Object.keys(jsonInputs).forEach(key => {
        jsonInputs[key].addEventListener('input', (e) => {
            const val = e.target.value.trim();
            if (!val) {
                errors[key].textContent = '';
                parsedData[`q${key}`] = [];
                updatePreview();
                return;
            }

            try {
                const parsed = JSON.parse(val);
                if (!Array.isArray(parsed)) {
                    throw new Error("Input must be a JSON array of objects.");
                }
                
                // Validate structure loosely
                const isValid = parsed.every(item => item.hasOwnProperty('question') && item.hasOwnProperty('answer'));
                if (!isValid) {
                    throw new Error("Each object must have 'question' and 'answer' keys.");
                }

                errors[key].textContent = '';
                jsonInputs[key].style.borderColor = 'var(--border-color)';
                parsedData[`q${key}`] = parsed;
                updatePreview();

            } catch (err) {
                errors[key].textContent = err.message;
                jsonInputs[key].style.borderColor = 'var(--danger)';
            }
        });
    });

    // Listeners for settings
    fontSizeSlider.addEventListener('input', (e) => {
        currentFontSize = parseInt(e.target.value);
        fontSizeVal.textContent = currentFontSize;
        previewContainer.style.fontSize = `${currentFontSize}px`;
    });

    colRadios.forEach(radio => {
        radio.addEventListener('change', (e) => {
            currentColumns = parseInt(e.target.value);
            if(currentColumns === 2) {
                previewContainer.classList.add('cols-2');
            } else {
                previewContainer.classList.remove('cols-2');
            }
        });
    });

    function updatePreview() {
        const hasData = parsedData.q2marks.length || parsedData.q6marks.length || parsedData.q16marks.length;
        
        if (!hasData) {
            previewContainer.innerHTML = `
                <div class="empty-state">
                    <svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
                    <p>Paste JSON to see a preview of your document structure.</p>
                </div>
            `;
            return;
        }

        let html = '';
        
        if (parsedData.q2marks.length > 0) {
            html += `<div class="preview-section-title">2 Marks Questions</div>`;
            parsedData.q2marks.forEach((item, index) => {
                html += `<div class="preview-q">Q${index + 1}: ${item.question}</div>`;
                html += `<div class="preview-a">${item.answer.replace(/\n/g, '<br>')}</div>`;
            });
        }

        if (parsedData.q6marks.length > 0) {
            html += `<div class="preview-section-title">6 Marks Questions</div>`;
            parsedData.q6marks.forEach((item, index) => {
                html += `<div class="preview-q">Q${index + 1}: ${item.question}</div>`;
                html += `<div class="preview-a">${item.answer.replace(/\n/g, '<br>')}</div>`;
            });
        }

        if (parsedData.q16marks.length > 0) {
            html += `<div class="preview-section-title">16 Marks Questions</div>`;
            parsedData.q16marks.forEach((item, index) => {
                html += `<div class="preview-q">Q${index + 1}: ${item.question}</div>`;
                html += `<div class="preview-a">${item.answer.replace(/\n/g, '<br>')}</div>`;
            });
        }

        previewContainer.innerHTML = html;
    }

    generateBtn.addEventListener('click', async () => {
        // Check if there are any errors or if all inputs are empty
        const hasErrors = Object.values(errors).some(el => el.textContent !== '');
        if (hasErrors) {
            alert('Please fix JSON errors before generating.');
            return;
        }

        const hasData = parsedData.q2marks.length || parsedData.q6marks.length || parsedData.q16marks.length;
        if (!hasData) {
            alert('Please provide at least some questions.');
            return;
        }

        // Prepare request body
        const requestBody = {
            q2marks: parsedData.q2marks,
            q6marks: parsedData.q6marks,
            q16marks: parsedData.q16marks,
            columns: currentColumns,
            fontSize: currentFontSize
        };

        // Loading state
        btnText.style.display = 'none';
        loader.style.display = 'block';
        generateBtn.disabled = true;

        try {
            const response = await fetch('/generate-docx', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(requestBody)
            });

            if (!response.ok) {
                throw new Error('Failed to generate document');
            }

            // Download file
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'generated_qa_book.docx';
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            a.remove();

        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred while generating the document.');
        } finally {
            // Reset loading state
            btnText.style.display = 'block';
            loader.style.display = 'none';
            generateBtn.disabled = false;
        }
    });
});
