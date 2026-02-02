// function showToast(message, type = "info", duration = 3000) {
//   const toast = document.createElement("div");

//   toast.className = `
//     toast fixed top-6 right-6 z-50
//     px-6 py-4 rounded-xl text-white font-semibold text-sm
//     flex items-center gap-3 shadow-2xl
//     ${
//       type === "error"
//         ? "bg-gradient-to-r from-red-500 to-red-600"
//         : type === "success"
//         ? "bg-gradient-to-r from-green-500 to-green-600"
//         : type === "warning"
//         ? "bg-gradient-to-r from-yellow-500 to-yellow-600"
//         : "bg-gradient-to-r from-blue-500 to-indigo-600"
//     }
//   `;

//   toast.textContent = message;
//   document.body.appendChild(toast);

//   setTimeout(() => {
//     toast.remove();
//   }, duration);
// }
function showToast(message, type = "info", duration = 3000) {
  const toast = document.createElement("div");

  // Icon based on type
  const icons = {
    error: `<svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
      <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"/>
    </svg>`,
    success: `<svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
      <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/>
    </svg>`,
    warning: `<svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
      <path fill-rule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clip-rule="evenodd"/>
    </svg>`,
    info: `<svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
      <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clip-rule="evenodd"/>
    </svg>`
  };

  const styles = {
    error: "bg-red-50 text-red-800",
    success: "bg-green-50 text-green-800",
    warning: "bg-amber-50 text-amber-800",
    info: "bg-blue-50 text-blue-800"
  };

  const iconStyles = {
    error: "text-red-500",
    success: "text-green-500",
    warning: "text-amber-500",
    info: "text-blue-500"
  };

  toast.className = `
    toast fixed top-6 right-6 z-50
    px-4 py-3 rounded-xl
    flex items-center gap-3
    min-w-[280px] max-w-md
    shadow-lg backdrop-blur-sm
    animate-slide-in
    ${styles[type] || styles.info}
  `;

  toast.innerHTML = `
    <div class="${iconStyles[type] || iconStyles.info}">
      ${icons[type] || icons.info}
    </div>
    <span class="font-medium text-sm flex-1">${message}</span>
    <button onclick="this.parentElement.remove()" class="text-gray-400 hover:text-gray-600 transition-colors">
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/>
      </svg>
    </button>
  `;

  document.body.appendChild(toast);

  // Add slide-in animation
  setTimeout(() => {
    toast.style.animation = "slide-out 0.3s ease-out forwards";
    setTimeout(() => toast.remove(), 300);
  }, duration);
}

// Add these styles to your CSS
const style = document.createElement('style');
style.textContent = `
  @keyframes slide-in {
    from {
      transform: translateX(400px);
      opacity: 0;
    }
    to {
      transform: translateX(0);
      opacity: 1;
    }
  }

  @keyframes slide-out {
    from {
      transform: translateX(0);
      opacity: 1;
    }
    to {
      transform: translateX(400px);
      opacity: 0;
    }
  }

  .animate-slide-in {
    animation: slide-in 0.3s ease-out;
  }
`;
document.head.appendChild(style);
