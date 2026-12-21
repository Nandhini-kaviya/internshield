
document.addEventListener("DOMContentLoaded", function () {

    const fileInput = document.getElementById("file");
    const fileName = document.getElementById("file-name");

    if (fileInput && fileName) {
        fileInput.addEventListener("change", function () {

            const file = this.files[0];

            if (!file) {
                fileName.textContent = "Choose a file";
                return;
            }

            const allowed = ["pdf", "docx", "png", "jpg", "jpeg"];
            const extension = file.name.split(".").pop().toLowerCase();

            if (!allowed.includes(extension)) {
                alert("Please upload PDF, DOCX, PNG or JPG.");
                this.value = "";
                fileName.textContent = "Choose a file";
                return;
            }

            if (file.size > 10 * 1024 * 1024) {
                alert("Maximum file size is 10 MB.");
                this.value = "";
                fileName.textContent = "Choose a file";
                return;
            }

            fileName.textContent = "Selected: " + file.name;
        });
    }

    document.querySelectorAll("form").forEach(function (form) {
        form.addEventListener("submit", function () {
            const button = form.querySelector("button[type='submit']");

            if (button && button.classList.contains("analyze-btn")) {
                button.textContent = "Processing...";
                button.disabled = true;
            }
        });
    });

});
