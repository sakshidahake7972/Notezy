/**
 * Notezy — Interactive Client Script
 * Handles live search suggestions, preview modal, bookmark toggles,
 * upload modal dropzone, FAQ accordion, password visibility & strength meter,
 * flash dismissal, mobile drawer, and scroll reveal animations.
 */

(function () {
  "use strict";

  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute("content") || "";
  const isAuthenticated = document.body.dataset.authenticated === "true";

  // -------------------------------------------------------------------------
  // Toast Notifications
  // -------------------------------------------------------------------------
  function showToast(message, type = "info") {
    const container = document.getElementById("toastContainer");
    if (!container) return;
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
      toast.style.opacity = "0";
      toast.style.transform = "translateX(14px)";
      toast.style.transition = "all 200ms ease";
      setTimeout(() => toast.remove(), 220);
    }, 3400);
  }

  // -------------------------------------------------------------------------
  // Navbar Scroll Shadow & Mobile Menu
  // -------------------------------------------------------------------------
  const navbar = document.getElementById("navbar");
  if (navbar) {
    window.addEventListener("scroll", () => {
      navbar.classList.toggle("scrolled", window.scrollY > 12);
    }, { passive: true });
  }

  const mobileMenuBtn = document.getElementById("mobileMenuBtn");
  const mobileDrawer = document.getElementById("mobileDrawer");
  if (mobileMenuBtn && mobileDrawer) {
    mobileMenuBtn.addEventListener("click", () => {
      const open = mobileDrawer.classList.toggle("open");
      mobileMenuBtn.setAttribute("aria-expanded", String(open));
    });
    mobileDrawer.querySelectorAll("a, button").forEach((el) => {
      el.addEventListener("click", () => {
        mobileDrawer.classList.remove("open");
        mobileMenuBtn.setAttribute("aria-expanded", "false");
      });
    });
  }

  // Flash message close buttons
  document.querySelectorAll(".flash-close").forEach((btn) => {
    btn.addEventListener("click", () => btn.closest(".flash")?.remove());
  });

  // -------------------------------------------------------------------------
  // Modal Helpers
  // -------------------------------------------------------------------------
  function openModal(id) {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeModal(id) {
    const el = document.getElementById(id);
    if (!el) return;
    el.classList.remove("open");
    if (!document.querySelector(".modal-backdrop.open")) {
      document.body.style.overflow = "";
    }
  }

  document.querySelectorAll("[data-close-modal]").forEach((btn) => {
    btn.addEventListener("click", () => closeModal(btn.getAttribute("data-close-modal")));
  });

  document.querySelectorAll(".modal-backdrop").forEach((backdrop) => {
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) closeModal(backdrop.id);
    });
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      document.querySelectorAll(".modal-backdrop.open").forEach((m) => closeModal(m.id));
    }
  });

  document.querySelectorAll("[data-open-upload]").forEach((btn) => {
    btn.addEventListener("click", () => openModal("uploadModal"));
  });

  // -------------------------------------------------------------------------
  // Live Search Suggestions (Hero Search Bar)
  // -------------------------------------------------------------------------
  const heroInput = document.getElementById("heroSearchInput");
  const heroSuggestions = document.getElementById("heroSuggestions");
  let searchTimer = null;

  if (heroInput && heroSuggestions) {
    heroInput.addEventListener("input", () => {
      clearTimeout(searchTimer);
      const query = heroInput.value.trim();
      if (query.length < 2) {
        heroSuggestions.classList.remove("open");
        heroSuggestions.innerHTML = "";
        return;
      }

      searchTimer = setTimeout(async () => {
        try {
          const res = await fetch(`/api/resources?q=${encodeURIComponent(query)}`);
          if (!res.ok) return;
          const items = await res.json();

          if (!items.length) {
            heroSuggestions.innerHTML = `
              <div class="suggestion-item">
                <div>
                  <div class="suggestion-title">No quick matches for "${escapeHtml(query)}"</div>
                  <div class="suggestion-meta">Press Search to view the full library</div>
                </div>
              </div>`;
          } else {
            heroSuggestions.innerHTML = items.slice(0, 6).map((item) => `
              <button type="button" class="suggestion-item" data-suggest-preview="${item.id}">
                <div>
                  <div class="suggestion-title">${escapeHtml(item.title)}</div>
                  <div class="suggestion-meta">${escapeHtml(item.subject)} · ${escapeHtml(item.semester)} · ${escapeHtml(item.file_type)}</div>
                </div>
                <span class="badge badge-purple">${escapeHtml(item.category.toUpperCase())}</span>
              </button>`).join("");
          }
          heroSuggestions.classList.add("open");

          heroSuggestions.querySelectorAll("[data-suggest-preview]").forEach((btn) => {
            btn.addEventListener("click", () => {
              heroSuggestions.classList.remove("open");
              openPreview(btn.getAttribute("data-suggest-preview"));
            });
          });
        } catch (_err) {
          // Silently skip suggestions if network request fails
        }
      }, 220);
    });

    document.addEventListener("click", (e) => {
      if (!e.target.closest(".hero-search-wrap")) {
        heroSuggestions.classList.remove("open");
      }
    });
  }

  // -------------------------------------------------------------------------
  // Resource Preview Modal
  // -------------------------------------------------------------------------
  let currentPreviewId = null;

  async function openPreview(resourceId) {
    currentPreviewId = resourceId;
    const titleEl = document.getElementById("previewTitle");
    const descEl = document.getElementById("previewDescription");
    const badgesEl = document.getElementById("previewBadges");
    const metaEl = document.getElementById("previewMeta");
    const contentEl = document.getElementById("previewContent");
    const downloadBtn = document.getElementById("previewDownloadBtn");
    const bookmarkBtn = document.getElementById("previewBookmarkBtn");

    if (!titleEl) return;
    titleEl.textContent = "Loading preview…";
    descEl.textContent = "";
    contentEl.textContent = "Fetching file content…";
    contentEl.classList.remove("code");
    openModal("previewModal");

    try {
      const res = await fetch(`/api/resources/${encodeURIComponent(resourceId)}/preview`);
      if (!res.ok) throw new Error("Failed to load preview");
      const data = await res.json();

      titleEl.textContent = data.title;
      descEl.textContent = data.description;
      badgesEl.innerHTML = `
        <span class="badge badge-purple">${escapeHtml(data.category.toUpperCase())}</span>
        <span class="badge badge-neutral">${escapeHtml(data.semester)}</span>
        <span class="badge badge-indigo">${escapeHtml(data.file_type)}</span>
      `;
      metaEl.innerHTML = `
        <div class="preview-meta-item"><span>Subject</span><strong>${escapeHtml(data.subject)}</strong></div>
        <div class="preview-meta-item"><span>Author</span><strong>${escapeHtml(data.author)}</strong></div>
        <div class="preview-meta-item"><span>Size</span><strong>${escapeHtml(data.file_size)}</strong></div>
        <div class="preview-meta-item"><span>Downloads</span><strong>${data.downloads}</strong></div>
      `;
      contentEl.textContent = data.preview_text;
      if (data.is_code) contentEl.classList.add("code");

      downloadBtn.href = data.download_url;
      bookmarkBtn.textContent = data.bookmarked ? "Saved ✓" : "Save Bookmark";
      bookmarkBtn.dataset.resourceId = String(data.id);
    } catch (_err) {
      titleEl.textContent = "Preview Unavailable";
      contentEl.textContent = "Could not load this file preview right now. Please try downloading it directly.";
    }
  }

  document.addEventListener("click", (e) => {
    const previewTrigger = e.target.closest("[data-preview-id]");
    if (previewTrigger) {
      openPreview(previewTrigger.getAttribute("data-preview-id"));
    }
  });

  const copyPreviewBtn = document.getElementById("copyPreviewBtn");
  if (copyPreviewBtn) {
    copyPreviewBtn.addEventListener("click", async () => {
      const text = document.getElementById("previewContent")?.textContent || "";
      try {
        await navigator.clipboard.writeText(text);
        showToast("Preview content copied to clipboard!", "success");
      } catch (_err) {
        showToast("Could not copy automatically. Select the text manually.", "error");
      }
    });
  }

  // -------------------------------------------------------------------------
  // Bookmark Toggle (Synced with Flask SQLite API)
  // -------------------------------------------------------------------------
  async function toggleBookmark(resourceId, btnEl) {
    if (!isAuthenticated) {
      showToast("Please log in to save bookmarks to your dashboard.", "error");
      return;
    }
    try {
      const res = await fetch(`/api/bookmarks/${encodeURIComponent(resourceId)}`, {
        method: "POST",
        headers: { "X-CSRF-Token": csrfToken },
      });
      const data = await res.json();
      if (!res.ok) {
        showToast(data.message || "Could not update bookmark.", "error");
        return;
      }

      // Sync all buttons for this resource on the page
      document.querySelectorAll(`[data-bookmark-id="${resourceId}"]`).forEach((el) => {
        el.classList.toggle("active", data.bookmarked);
        const svg = el.querySelector("svg");
        if (svg) svg.setAttribute("fill", data.bookmarked ? "currentColor" : "none");
      });

      const modalBtn = document.getElementById("previewBookmarkBtn");
      if (modalBtn && currentPreviewId === String(resourceId)) {
        modalBtn.textContent = data.bookmarked ? "Saved ✓" : "Save Bookmark";
      }

      showToast(data.message, "success");
    } catch (_err) {
      showToast("Network error while saving bookmark.", "error");
    }
  }

  document.addEventListener("click", (e) => {
    const bBtn = e.target.closest("[data-bookmark-id]");
    if (bBtn) {
      toggleBookmark(bBtn.getAttribute("data-bookmark-id"), bBtn);
    }
  });

  const previewBookmarkBtn = document.getElementById("previewBookmarkBtn");
  if (previewBookmarkBtn) {
    previewBookmarkBtn.addEventListener("click", () => {
      const id = previewBookmarkBtn.dataset.resourceId;
      if (id) toggleBookmark(id, previewBookmarkBtn);
    });
  }

  // -------------------------------------------------------------------------
  // Upload Dropzone Feedback
  // -------------------------------------------------------------------------
  const fileInput = document.getElementById("upFile");
  const dropzone = document.getElementById("uploadDropzone");
  const fileNameLabel = document.getElementById("selectedFileName");

  if (fileInput && dropzone && fileNameLabel) {
    const showFile = () => {
      const file = fileInput.files?.[0];
      fileNameLabel.textContent = file ? `Selected: ${file.name} (${(file.size / 1024).toFixed(1)} KB)` : "";
    };
    fileInput.addEventListener("change", showFile);

    ["dragenter", "dragover"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.add("dragover");
      });
    });
    ["dragleave", "drop"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.remove("dragover");
      });
    });
    dropzone.addEventListener("drop", (e) => {
      const dropped = e.dataTransfer?.files;
      if (dropped?.length) {
        fileInput.files = dropped;
        showFile();
      }
    });
  }

  // -------------------------------------------------------------------------
  // Password Visibility Toggle & Strength Bar
  // -------------------------------------------------------------------------
  document.querySelectorAll("[data-toggle-password]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = document.getElementById(btn.getAttribute("data-toggle-password"));
      if (!target) return;
      const isHidden = target.type === "password";
      target.type = isHidden ? "text" : "password";
      btn.textContent = isHidden ? "Hide" : "Show";
    });
  });

  const regPassword = document.getElementById("regPassword");
  const strengthBar = document.getElementById("strengthBar");
  if (regPassword && strengthBar) {
    const bars = strengthBar.querySelectorAll("span");
    regPassword.addEventListener("input", () => {
      const val = regPassword.value;
      let score = 0;
      if (val.length >= 6) score++;
      if (val.length >= 10) score++;
      if (/[A-Z]/.test(val) && /[0-9]/.test(val)) score++;
      if (/[^A-Za-z0-9]/.test(val)) score++;
      const colors = ["#ef4444", "#f59e0b", "#6366f1", "#7c3aed"];
      bars.forEach((bar, i) => {
        bar.style.backgroundColor = i < score ? colors[Math.max(0, score - 1)] : "#e6e2f3";
      });
    });
  }

  // -------------------------------------------------------------------------
  // FAQ Accordion
  // -------------------------------------------------------------------------
  document.querySelectorAll(".faq-question").forEach((btn) => {
    btn.addEventListener("click", () => {
      btn.closest(".faq-item")?.classList.toggle("open");
    });
  });

  // -------------------------------------------------------------------------
  // Scroll Reveal Animations
  // -------------------------------------------------------------------------
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && reveals.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 }
    );
    reveals.forEach((el) => observer.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("visible"));
  }

  function escapeHtml(str) {
    return String(str)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }
})();
