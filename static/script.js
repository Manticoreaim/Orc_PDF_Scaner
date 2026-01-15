const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const uploadedList = document.getElementById('uploaded-files');
const processedList = document.getElementById('processed-files');
const startBtn = document.getElementById('start-btn');
const progressBar = document.getElementById('progress-bar');
const progressText = document.getElementById('progress-text');
const progressContainer = document.getElementById('progress-container');

let uploadedFiles = [];

dropZone.addEventListener('click', () => fileInput.click());

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = '#007BFF';
});

dropZone.addEventListener('dragleave', () => {
    dropZone.style.borderColor = '#ccc';
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = '#ccc';
    const files = e.dataTransfer.files;
    handleFiles(files);
});

fileInput.addEventListener('change', (e) => {
    handleFiles(e.target.files);
});

function handleFiles(files) {
    for (let file of files) {
        if (file.type === 'application/pdf') {
            const li = document.createElement('li');
            li.textContent = file.name;
            uploadedList.appendChild(li);

            // Upload file
            const formData = new FormData();
            formData.append('files', file);

            fetch('/upload', {
                method: 'POST',
                body: formData
            }).then(response => response.json()).then(data => {
                uploadedFiles.push(...data.paths);
                startBtn.disabled = false;
            });
        }
    }
}

startBtn.addEventListener('click', () => {
    if (!uploadedFiles.length) return;

    progressContainer.style.display = 'block';

    fetch('/process', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ paths: uploadedFiles })
    }).then(response => response.json()).then(data => {
        progressText.textContent = '100%';
        progressBar.value = 100;

        data.forEach(item => {
            const li = document.createElement('li');
            if (item.status === 'success') {
                const link = document.createElement('a');
                link.href = `/download/${item.output}`;
                link.textContent = item.output;
                link.download = '';
                li.appendChild(link);
            } else {
                li.textContent = `${item.original} - ошибка: ${item.error}`;
            }
            processedList.appendChild(li);
        });

        document.getElementById('result-list').style.display = 'block';
    });
});

