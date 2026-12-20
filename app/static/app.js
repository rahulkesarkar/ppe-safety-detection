(() => {
  "use strict";

  const imageInput = document.getElementById("imageInput");
  const fileName = document.getElementById("fileName");
  const analyzeButton = document.getElementById("analyzeButton");
  const message = document.getElementById("message");
  const canvas = document.getElementById("previewCanvas");
  const context = canvas.getContext("2d");
  const previewEmpty = document.getElementById("previewEmpty");
  const previewPanel = document.querySelector(".preview-panel");
  const confidence = document.getElementById("confidence");
  const confidenceValue = document.getElementById("confidenceValue");

  let selectedFile = null;
  let selectedImage = null;
  let previewReady = false;
  let requestInProgress = false;
  let activeObjectUrl = null;

  const classColors = {
    helmet: "#2672d8",
    vest: "#15956b",
    no_helmet: "#d34b43",
    no_vest: "#a05ac7"
  };
  const labels = {
    helmet: "Helmet",
    vest: "Vest",
    no_helmet: "No helmet",
    no_vest: "No vest"
  };

  function showMessage(text, kind = "info") {
    message.textContent = text;
    message.classList.toggle("message-error", kind === "error");
    message.classList.toggle("message-success", kind === "success");
    message.classList.toggle("message-info", kind === "info");
    message.setAttribute("role", kind === "error" ? "alert" : "status");
    message.setAttribute("aria-live", kind === "error" ? "assertive" : "polite");
  }

  async function refreshHealth() {
    const badge = document.getElementById("healthBadge");
    try {
      const response = await fetch("/api/v1/health", { cache: "no-store" });
      if (!response.ok) throw new Error("Health check failed");
      const data = await response.json();
      if (!data.checkpoint_present) {
        badge.textContent = "Checkpoint missing";
        badge.className = "status status-bad";
      } else if (data.model_loaded) {
        badge.textContent = "M70 model ready · local CPU";
        badge.className = "status status-ok";
      } else if (data.model_load_error) {
        badge.textContent = `Model load failed · ${data.model_load_error}`;
        badge.className = "status status-bad";
      } else {
        badge.textContent = "Checkpoint found · model not loaded";
        badge.className = "status status-warn";
      }
    } catch (_error) {
      badge.textContent = "Service unavailable";
      badge.className = "status status-bad";
    }
  }

  refreshHealth();

  confidence.addEventListener("input", () => {
    confidenceValue.value = Number(confidence.value).toFixed(2);
  });

  imageInput.addEventListener("change", () => {
    const file = imageInput.files && imageInput.files[0];
    if (!file) return;

    const extension = file.name.toLowerCase().split(".").pop();
    const allowedExtensions = ["jpg", "jpeg", "png", "webp"];
    const isAllowedExtension = allowedExtensions.includes(extension);
    const isWithinSizeLimit = file.size <= 10 * 1024 * 1024;

    if (!isAllowedExtension || !isWithinSizeLimit) {
      selectedFile = null;
      selectedImage = null;
      previewReady = false;
      analyzeButton.disabled = true;
      imageInput.value = "";
      fileName.textContent = !isAllowedExtension ? "Unsupported file type" : "File exceeds 10 MB";
      resetResults();
      document.getElementById("detectionsEmpty").textContent = !isAllowedExtension
        ? "No analysis was run. Choose an actual JPG, JPEG, PNG, or WEBP image."
        : "No analysis was run. The selected file exceeds the 10 MB upload limit.";
      showMessage(
        !isAllowedExtension
          ? "Unsupported file type. Choose an actual JPG, JPEG, PNG, or WEBP image."
          : "This file is larger than 10 MB. Choose a smaller image.",
        "error"
      );
      if (activeObjectUrl) URL.revokeObjectURL(activeObjectUrl);
      activeObjectUrl = null;
      return;
    }

    selectedFile = file;
    selectedImage = null;
    previewReady = false;
    analyzeButton.disabled = true;
    fileName.textContent = file.name;
    showMessage("Checking that the selected file is a readable image…", "info");
    resetResults();

    if (activeObjectUrl) URL.revokeObjectURL(activeObjectUrl);
    activeObjectUrl = URL.createObjectURL(file);
    const objectUrl = activeObjectUrl;
    const img = new Image();
    img.onload = () => {
      selectedImage = img;
      previewReady = true;
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      context.clearRect(0, 0, canvas.width, canvas.height);
      context.drawImage(img, 0, 0);
      canvas.hidden = false;
      previewEmpty.hidden = true;
      previewPanel.classList.add("has-preview");
      document.getElementById("imageDimensions").textContent = `${canvas.width} × ${canvas.height}`;
      showMessage("Image ready. Run detection when you are ready.", "info");
      analyzeButton.disabled = requestInProgress;
      URL.revokeObjectURL(objectUrl);
      if (activeObjectUrl === objectUrl) activeObjectUrl = null;
    };
    img.onerror = () => {
      if (activeObjectUrl === objectUrl) {
        URL.revokeObjectURL(objectUrl);
        activeObjectUrl = null;
      }
      selectedFile = null;
      selectedImage = null;
      previewReady = false;
      imageInput.value = "";
      fileName.textContent = "Invalid image content";
      analyzeButton.disabled = true;
      resetResults();
      document.getElementById("detectionsEmpty").textContent =
        "No analysis was run. The selected file could not be decoded as an image.";
      showMessage(
        "Invalid image content. Nothing was analyzed. Choose a real JPG, JPEG, PNG, or WEBP image; changing a text file's name to .jpg does not convert it into an image.",
        "error"
      );
    };
    img.src = objectUrl;
  });

  analyzeButton.addEventListener("click", async () => {
    if (!selectedFile || !previewReady || requestInProgress) return;
    requestInProgress = true;
    imageInput.disabled = true;
    analyzeButton.disabled = true;
    showMessage("Running local inference…", "info");

    const body = new FormData();
    body.append("image", selectedFile, selectedFile.name);
    try {
      const response = await fetch(`/api/v1/predict?confidence=${encodeURIComponent(confidence.value)}`, {
        method: "POST",
        body,
        cache: "no-store"
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.message || `Prediction failed (HTTP ${response.status}).`);
      }
      if (!Array.isArray(data.detections) || !data.class_counts || !data.inference) {
        throw new Error("The server returned an incomplete detection result. Check the local server log.");
      }

      renderDetections(data.detections);
      document.getElementById("countHelmet").textContent = data.class_counts.helmet ?? 0;
      document.getElementById("countVest").textContent = data.class_counts.vest ?? 0;
      document.getElementById("countNoHelmet").textContent = data.class_counts.no_helmet ?? 0;
      document.getElementById("countNoVest").textContent = data.class_counts.no_vest ?? 0;
      document.getElementById("latency").textContent = `${data.inference.latency_ms} ms · ${data.detection_count} detections`;
      document.getElementById("detectionsEmpty").hidden = data.detection_count !== 0;
      document.getElementById("detectionsEmpty").textContent = "No detections above the selected confidence filter.";
      showMessage("Analysis complete. Review detections carefully; they are not a safety decision.", "success");
      await refreshHealth();
    } catch (error) {
      showMessage(error instanceof Error ? error.message : "Prediction failed.", "error");
    } finally {
      requestInProgress = false;
      imageInput.disabled = false;
      analyzeButton.disabled = !previewReady;
    }
  });

  function resetResults() {
    document.getElementById("countHelmet").textContent = "—";
    document.getElementById("countVest").textContent = "—";
    document.getElementById("countNoHelmet").textContent = "—";
    document.getElementById("countNoVest").textContent = "—";
    document.getElementById("latency").textContent = "";
    document.getElementById("detectionsTable").hidden = true;
    document.getElementById("detectionsBody").replaceChildren();
    document.getElementById("detectionsEmpty").textContent = "Run detection to see results.";
    document.getElementById("detectionsEmpty").hidden = false;
    document.getElementById("imageDimensions").textContent = "";
    canvas.hidden = true;
    previewEmpty.hidden = false;
    previewPanel.classList.remove("has-preview");
  }

  function renderDetections(detections) {
    if (!selectedImage) return;
    canvas.width = selectedImage.naturalWidth;
    canvas.height = selectedImage.naturalHeight;
    context.drawImage(selectedImage, 0, 0);
    context.lineWidth = Math.max(2, canvas.width / 450);
    context.font = `bold ${Math.max(13, canvas.width / 55)}px sans-serif`;

    detections.forEach((item) => {
      const [x1, y1, x2, y2] = item.bbox_xyxy;
      const color = classColors[item.class_name] || "#253746";
      const text = `${labels[item.class_name] || item.class_name} ${(item.confidence * 100).toFixed(1)}%`;
      context.strokeStyle = color;
      context.fillStyle = color;
      context.strokeRect(x1, y1, x2 - x1, y2 - y1);
      const textWidth = context.measureText(text).width;
      const labelHeight = Math.max(24, canvas.width / 55);
      const labelY = Math.max(0, y1 - labelHeight);
      context.fillRect(x1, labelY, textWidth + 12, labelHeight);
      context.fillStyle = "#fff";
      context.fillText(text, x1 + 6, labelY + Math.max(17, canvas.width / 75));
    });

    const tbody = document.getElementById("detectionsBody");
    tbody.replaceChildren();
    detections.forEach((item) => {
      const row = document.createElement("tr");
      const classCell = document.createElement("td");
      const confidenceCell = document.createElement("td");
      const boxCell = document.createElement("td");
      classCell.textContent = labels[item.class_name] || item.class_name;
      confidenceCell.textContent = `${(item.confidence * 100).toFixed(2)}%`;
      boxCell.textContent = item.bbox_xyxy.map((value) => Number(value).toFixed(1)).join(", ");
      row.append(classCell, confidenceCell, boxCell);
      tbody.append(row);
    });
    document.getElementById("detectionsTable").hidden = detections.length === 0;
  }
})();
