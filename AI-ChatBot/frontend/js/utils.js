function showToast(message, type = "info") {
  const toast = document.createElement("div");
  toast.className = `fixed bottom-6 right-6 px-4 py-2 rounded shadow text-white transition ${
    type === "error" ? "bg-red-500" :
    type === "success" ? "bg-green-500" :
    "bg-blue-500"
  }`;
  toast.textContent = message;
  document.body.appendChild(toast);

  setTimeout(() => {
    toast.remove();
  }, 3000);
}
