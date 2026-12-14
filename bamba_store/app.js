/* ==========================================================================
   BAMBA STORE — Interactive Basketball Equipment Storefront
   ========================================================================== */

const PRODUCTS = [
  {
    id: 1,
    name: "Bamba Apex Pro X1",
    subtitle: "Amorti Air-Boost • Carbone",
    category: "chaussures",
    categoryLabel: "Chaussures Signature",
    priceFcfa: 85000,
    oldPriceFcfa: 98000,
    rating: "4.9",
    reviews: 142,
    badge: "DROP #01",
    badgeGold: true,
    image: "assets/hero-sneaker.jpg",
    sizes: ["41", "42", "43", "44", "45"],
    desc: "Chaussure montante haute performance avec plaque carbone anti-torsion, mousse réactive double densité et grip chevron multi-directionnel pour parquet.",
    specs: [
      "Poids ultra-léger : 310g (pointure 42)",
      "Renfort latéral pour changements de direction explosifs",
      "Empeigne mesh balistique respirante"
    ]
  },
  {
    id: 2,
    name: "Bamba Court Royale Gold",
    subtitle: "Low-Top • Semelle Icy Grip",
    category: "chaussures",
    categoryLabel: "Chaussures Performance",
    priceFcfa: 79000,
    oldPriceFcfa: 95000,
    rating: "4.9",
    reviews: 98,
    badge: "-17%",
    badgeGold: true,
    image: "assets/white-gold-sneaker.jpg",
    sizes: ["40", "41", "42", "43", "44"],
    desc: "Modèle tige basse pensé pour les meneurs rapides. Semelle translucide haute adhérence et finitions dorées édition Champions.",
    specs: [
      "Adhérence chirurgicale sur parquet propre ou poussiéreux",
      "Col rembourré ergonomique anti-frottement",
      "Restitution d'énergie maximale au premier pas"
    ]
  },
  {
    id: 3,
    name: "Ballon Match Bamba Pro 7",
    subtitle: "Cuir Composite • Indoor/Outdoor",
    category: "ballons",
    categoryLabel: "Ballons Officiels",
    priceFcfa: 28000,
    oldPriceFcfa: 34000,
    rating: "4.8",
    reviews: 215,
    badge: "BEST-SELLER",
    badgeGold: false,
    image: "assets/pro-basketball.jpg",
    sizes: ["Taille 7 (H)", "Taille 6 (F)"],
    desc: "Ballon officiel taille 7 en cuir composite micro-perforé. Rainures profondes pour un contrôle total au shoot et au dribble.",
    specs: [
      "Toucher souple dès la première prise en main",
      "Vessie butyle haute rétention d'air",
      "Résistant à l'abrasion sur bitume et parquet"
    ]
  },
  {
    id: 4,
    name: "Ensemble Maillot Arena 2026",
    subtitle: "Dry-Fit Mesh • Maillot + Short",
    category: "maillots",
    categoryLabel: "Maillots & Tenues",
    priceFcfa: 35000,
    oldPriceFcfa: null,
    rating: "4.9",
    reviews: 76,
    badge: "NOUVEAU",
    badgeGold: false,
    image: "assets/pro-jersey.jpg",
    sizes: ["S", "M", "L", "XL", "XXL"],
    desc: "Ensemble complet maillot et short en maille technique micro-aérée. Évacuation rapide de la transpiration et liberté de mouvement totale.",
    specs: [
      "Tissu technique 100% polyester recyclé respirant",
      "Coutures plates anti-irritation",
      "Finitions brodées Noir, Orange & Or"
    ]
  },
  {
    id: 5,
    name: "Pack Training & Sac Bamba",
    subtitle: "Sac + Manchon + Cônes + Filet",
    category: "accessoires",
    categoryLabel: "Entraînement Pro",
    priceFcfa: 42000,
    oldPriceFcfa: 50000,
    rating: "4.8",
    reviews: 64,
    badge: "PACK PRO",
    badgeGold: true,
    image: "assets/training-gear.jpg",
    sizes: ["Pack Complet", "Sac Seul"],
    desc: "L'arsenal complet d'entraînement : sac à dos avec compartiment ballon & chaussures, manchon compression, cônes d'agilité et filet chaîne acier.",
    specs: [
      "Sac imperméable 38L compartiment ventilé",
      "Manchon de tir compression UV + maintien musculaire",
      "6 cônes haute visibilité inclus"
    ]
  },
  {
    id: 6,
    name: "Panneau & Arceau Pro Glass",
    subtitle: "Acrylique 12mm • Arceau Double Ressort",
    category: "accessoires",
    categoryLabel: "Paniers & Terrains",
    priceFcfa: 165000,
    oldPriceFcfa: 190000,
    rating: "5.0",
    reviews: 31,
    badge: "PRO SERIES",
    badgeGold: true,
    image: "assets/streetball-hoop.jpg",
    sizes: ["120x80 cm", "140x90 cm"],
    desc: "Panneau de basket en acrylique transparent haute densité avec cadre acier renforcé et arceau dunkable à double ressort.",
    specs: [
      "Rebond authentique type arène NBA / FIBA",
      "Arceau acier plein 18mm avec filet anti-UV",
      "Support mural ou sur poteau réglable"
    ]
  },
  {
    id: 7,
    name: "Ballon Streetball Night Grip",
    subtitle: "Caoutchouc Haute Densité • Bitume",
    category: "ballons",
    categoryLabel: "Ballons Streetball",
    priceFcfa: 19500,
    oldPriceFcfa: null,
    rating: "4.7",
    reviews: 112,
    badge: "OUTDOOR",
    badgeGold: false,
    image: "assets/pro-basketball.jpg",
    sizes: ["Taille 7", "Taille 5 (Junior)"],
    desc: "Conçu spécialement pour les terrains extérieurs et les tournois 3x3. Adhérence renforcée même sur sol poussiéreux.",
    specs: [
      "Grip texturé profond longue durée",
      "Structure renforcée anti-déformation",
      "Valve étanche haute précision"
    ]
  },
  {
    id: 8,
    name: "Maillot Swingman Dakar Élite",
    subtitle: "Édition Streetball Brodé",
    category: "maillots",
    categoryLabel: "Maillots Streetball",
    priceFcfa: 26000,
    oldPriceFcfa: 31000,
    rating: "4.9",
    reviews: 89,
    badge: "ÉDITION LIMITÉE",
    badgeGold: true,
    image: "assets/pro-jersey.jpg",
    sizes: ["S", "M", "L", "XL"],
    desc: "Maillot sans manches coupe streetball avec numérotation thermocollée et liseré or championnat.",
    specs: [
      "Coupe moderne légèrement ample",
      "Col et emmanchures côtelés renforcés",
      "Séchage rapide ultra-léger"
    ]
  }
];

const state = {
  category: "all",
  sort: "featured",
  search: "",
  currency: "FCFA", // "FCFA" | "EUR"
  cart: [],
  wishlist: new Set(),
  selectedSizes: {},
  promoApplied: false,
  qvProductId: null,
  qvSize: null
};

// Initialize default selected size for every product
PRODUCTS.forEach(p => {
  state.selectedSizes[p.id] = p.sizes[0];
});

// Currency formatting
function formatPrice(fcfa) {
  if (state.currency === "EUR") {
    const eur = Math.round(fcfa / 655.957);
    return `${eur} €`;
  }
  return `${fcfa.toLocaleString("fr-FR")} FCFA`;
}

function updateAllStaticPrices() {
  document.querySelectorAll(".price-display[data-fcfa]").forEach(el => {
    const fcfa = Number(el.dataset.fcfa);
    el.textContent = formatPrice(fcfa);
  });
}

// Toast helper
function showToast(message) {
  const container = document.getElementById("toastContainer");
  const toast = document.createElement("div");
  toast.className = "toast";
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateY(8px)";
    toast.style.transition = "all 0.25s ease";
    setTimeout(() => toast.remove(), 260);
  }, 2600);
}

// Render Catalog
function renderProducts() {
  const grid = document.getElementById("productsGrid");
  const emptyState = document.getElementById("emptyState");

  let list = PRODUCTS.filter(p => {
    const matchCat = state.category === "all" || p.category === state.category;
    const q = state.search.trim().toLowerCase();
    const matchSearch =
      !q ||
      p.name.toLowerCase().includes(q) ||
      p.subtitle.toLowerCase().includes(q) ||
      p.categoryLabel.toLowerCase().includes(q);
    return matchCat && matchSearch;
  });

  if (state.sort === "price-asc") {
    list.sort((a, b) => a.priceFcfa - b.priceFcfa);
  } else if (state.sort === "price-desc") {
    list.sort((a, b) => b.priceFcfa - a.priceFcfa);
  } else if (state.sort === "rating") {
    list.sort((a, b) => Number(b.rating) - Number(a.rating));
  }

  if (list.length === 0) {
    grid.innerHTML = "";
    emptyState.hidden = false;
    return;
  }

  emptyState.hidden = true;
  grid.innerHTML = list
    .map(p => {
      const isFav = state.wishlist.has(p.id);
      const selectedSize = state.selectedSizes[p.id];
      return `
      <article class="product-card" data-id="${p.id}">
        <div class="product-media">
          <img src="${p.image}" alt="${p.name}" loading="lazy" />
          <span class="product-badge ${p.badgeGold ? "badge-gold" : ""}">${p.badge}</span>
          <div class="product-actions-float">
            <button class="float-circle-btn ${isFav ? "active" : ""}" onclick="toggleWishlist(${p.id})" title="Ajouter aux favoris" aria-label="Favori">
              ${isFav ? "♥" : "♡"}
            </button>
            <button class="float-circle-btn" onclick="openQuickView(${p.id})" title="Aperçu rapide" aria-label="Aperçu rapide">
              👁
            </button>
          </div>
        </div>

        <div class="product-body">
          <div class="product-meta-top">
            <span class="product-cat">${p.categoryLabel}</span>
            <span class="product-rating mono">★ ${p.rating} (${p.reviews})</span>
          </div>
          <h3 class="product-title">${p.name}</h3>
          <p class="product-subtitle">${p.subtitle}</p>

          <div class="size-pills">
            ${p.sizes
              .map(
                sz => `
              <button class="size-pill ${sz === selectedSize ? "selected" : ""}" onclick="selectCardSize(${p.id}, '${sz}')">
                ${sz}
              </button>
            `
              )
              .join("")}
          </div>

          <div class="product-footer">
            <div>
              ${p.oldPriceFcfa ? `<span class="product-old-price mono">${formatPrice(p.oldPriceFcfa)}</span>` : ""}
              <span class="product-price mono">${formatPrice(p.priceFcfa)}</span>
            </div>
            <button class="btn-add-card" onclick="addProductById(${p.id})">+ Ajouter</button>
          </div>
        </div>
      </article>
      `;
    })
    .join("");
}

window.selectCardSize = function (productId, size) {
  state.selectedSizes[productId] = size;
  renderProducts();
};

window.toggleWishlist = function (productId) {
  if (state.wishlist.has(productId)) {
    state.wishlist.delete(productId);
    showToast("Retiré des favoris");
  } else {
    state.wishlist.add(productId);
    showToast("Ajouté aux favoris ♥");
  }
  document.getElementById("wishlistCount").textContent = state.wishlist.size;
  renderProducts();
};

window.filterCatalog = function (cat) {
  state.category = cat;
  document.querySelectorAll(".filter-tab").forEach(btn => {
    btn.classList.toggle("active", btn.dataset.cat === cat);
  });
  renderProducts();
};

// Cart Logic
window.addProductById = function (productId, customSize = null) {
  const product = PRODUCTS.find(p => p.id === productId);
  if (!product) return;
  const size = customSize || state.selectedSizes[productId] || product.sizes[0];

  const existing = state.cart.find(item => item.id === productId && item.size === size);
  if (existing) {
    existing.qty += 1;
  } else {
    state.cart.push({
      id: product.id,
      name: product.name,
      priceFcfa: product.priceFcfa,
      image: product.image,
      size,
      qty: 1
    });
  }

  renderCart();
  showToast(`🏀 ${product.name} (${size}) ajouté au panier`);
  openCartDrawer();
};

window.quickAddHero = function () {
  addProductById(1, "43");
};

function updateCartQty(index, delta) {
  const item = state.cart[index];
  if (!item) return;
  item.qty += delta;
  if (item.qty <= 0) {
    state.cart.splice(index, 1);
  }
  renderCart();
}

function removeCartItem(index) {
  state.cart.splice(index, 1);
  renderCart();
}

window.updateCartQty = updateCartQty;
window.removeCartItem = removeCartItem;

function renderCart() {
  const listEl = document.getElementById("cartItemsList");
  const totalCount = state.cart.reduce((acc, item) => acc + item.qty, 0);
  document.getElementById("cartCount").textContent = totalCount;
  document.getElementById("cartItemsLabel").textContent = `${totalCount} article${totalCount > 1 ? "s" : ""}`;

  if (state.cart.length === 0) {
    listEl.innerHTML = `
      <div class="cart-empty">
        <p style="font-size: 34px; margin-bottom: 10px;">🏀</p>
        <p>Ton panier est vide pour l'instant.</p>
        <p style="font-size: 12px; color: var(--text-muted); margin-top: 6px;">Ajoute une paire ou un ballon pour commencer.</p>
      </div>
    `;
  } else {
    listEl.innerHTML = state.cart
      .map(
        (item, idx) => `
      <div class="cart-item">
        <img src="${item.image}" alt="${item.name}" />
        <div class="cart-item-info">
          <h4>${item.name}</h4>
          <p class="cart-item-meta">Taille / Option : <strong class="mono">${item.size}</strong></p>
          <div class="cart-item-controls">
            <div class="qty-box mono">
              <button onclick="updateCartQty(${idx}, -1)" aria-label="Diminuer">−</button>
              <span>${item.qty}</span>
              <button onclick="updateCartQty(${idx}, 1)" aria-label="Augmenter">+</button>
            </div>
            <strong class="mono">${formatPrice(item.priceFcfa * item.qty)}</strong>
          </div>
          <button class="cart-remove" onclick="removeCartItem(${idx})">Supprimer</button>
        </div>
      </div>
    `
      )
      .join("");
  }

  const subtotal = state.cart.reduce((acc, item) => acc + item.priceFcfa * item.qty, 0);
  const discount = state.promoApplied ? Math.round(subtotal * 0.1) : 0;
  const total = subtotal - discount;

  document.getElementById("cartSubtotal").textContent = formatPrice(subtotal);
  document.getElementById("cartDiscount").textContent = `-${formatPrice(discount)}`;
  document.getElementById("discountLine").hidden = !state.promoApplied || subtotal === 0;
  document.getElementById("cartTotal").textContent = formatPrice(total);
}

// Cart Drawer Controls
function openCartDrawer() {
  document.getElementById("cartDrawer").classList.add("open");
  document.getElementById("cartBackdrop").classList.add("open");
}

function closeCartDrawer() {
  document.getElementById("cartDrawer").classList.remove("open");
  document.getElementById("cartBackdrop").classList.remove("open");
}

// Quick View Modal
window.openQuickView = function (productId) {
  const p = PRODUCTS.find(item => item.id === productId);
  if (!p) return;

  state.qvProductId = p.id;
  state.qvSize = state.selectedSizes[p.id] || p.sizes[0];

  document.getElementById("qvImg").src = p.image;
  document.getElementById("qvImg").alt = p.name;
  document.getElementById("qvBadge").textContent = p.badge;
  document.getElementById("qvCategory").textContent = p.categoryLabel;
  document.getElementById("qvTitle").textContent = p.name;
  document.getElementById("qvRating").textContent = `★ ${p.rating} (${p.reviews} avis vérifiés)`;
  document.getElementById("qvPrice").textContent = formatPrice(p.priceFcfa);
  document.getElementById("qvDesc").textContent = p.desc;

  document.getElementById("qvSpecs").innerHTML = p.specs.map(s => `<li>${s}</li>`).join("");

  renderQvSizes(p.sizes);
  document.getElementById("quickViewModal").hidden = false;
};

function renderQvSizes(sizes) {
  const wrap = document.getElementById("qvSizes");
  wrap.innerHTML = sizes
    .map(
      sz => `
    <button class="size-pill ${sz === state.qvSize ? "selected" : ""}" onclick="selectQvSize('${sz}')">${sz}</button>
  `
    )
    .join("");
}

window.selectQvSize = function (sz) {
  state.qvSize = sz;
  const p = PRODUCTS.find(item => item.id === state.qvProductId);
  if (p) renderQvSizes(p.sizes);
};

// Countdown timer for Spotlight Drop
function startDropCountdown() {
  let remainingSeconds = 8 * 3600 + 42 * 60 + 19;
  setInterval(() => {
    remainingSeconds = remainingSeconds > 0 ? remainingSeconds - 1 : 8 * 3600 + 42 * 60 + 19;
    const h = String(Math.floor(remainingSeconds / 3600)).padStart(2, "0");
    const m = String(Math.floor((remainingSeconds % 3600) / 60)).padStart(2, "0");
    const s = String(remainingSeconds % 60).padStart(2, "0");
    document.getElementById("cdHours").textContent = h;
    document.getElementById("cdMins").textContent = m;
    document.getElementById("cdSecs").textContent = s;
  }, 1000);
}

// 3D Tilt effect on Hero card
function initHeroTilt() {
  const card = document.getElementById("heroTiltCard");
  if (!card) return;
  card.addEventListener("mousemove", e => {
    const rect = card.getBoundingClientRect();
    const x = (e.clientX - rect.left) / rect.width - 0.5;
    const y = (e.clientY - rect.top) / rect.height - 0.5;
    card.style.transform = `rotateY(${x * 9}deg) rotateX(${-y * 9}deg)`;
  });
  card.addEventListener("mouseleave", () => {
    card.style.transform = "rotateY(0deg) rotateX(0deg)";
  });
}

// Event Listeners
document.addEventListener("DOMContentLoaded", () => {
  renderProducts();
  renderCart();
  startDropCountdown();
  initHeroTilt();

  // Filter tabs
  document.querySelectorAll(".filter-tab").forEach(tab => {
    tab.addEventListener("click", () => {
      filterCatalog(tab.dataset.cat);
    });
  });

  // Bento category click -> filter + scroll
  document.querySelectorAll(".bento-card[data-filter-cat]").forEach(card => {
    card.addEventListener("click", () => {
      filterCatalog(card.dataset.filterCat);
      document.getElementById("catalogue").scrollIntoView({ behavior: "smooth" });
    });
  });

  // Sort select
  document.getElementById("sortSelect").addEventListener("change", e => {
    state.sort = e.target.value;
    renderProducts();
  });

  // Search drawer & input
  const searchDrawer = document.getElementById("searchDrawer");
  const searchInput = document.getElementById("globalSearchInput");

  document.getElementById("searchToggleBtn").addEventListener("click", () => {
    searchDrawer.classList.toggle("open");
    if (searchDrawer.classList.contains("open")) {
      setTimeout(() => searchInput.focus(), 180);
    }
  });

  document.getElementById("searchCloseBtn").addEventListener("click", () => {
    searchDrawer.classList.remove("open");
  });

  searchInput.addEventListener("input", e => {
    state.search = e.target.value;
    renderProducts();
    if (state.search.trim().length > 0) {
      document.getElementById("catalogue").scrollIntoView({ behavior: "smooth", block: "start" });
    }
  });

  document.getElementById("resetFiltersBtn").addEventListener("click", () => {
    state.category = "all";
    state.search = "";
    searchInput.value = "";
    filterCatalog("all");
  });

  // Currency toggle
  document.getElementById("currencyToggle").addEventListener("click", () => {
    state.currency = state.currency === "FCFA" ? "EUR" : "FCFA";
    document.getElementById("currencyLabel").textContent = state.currency;
    updateAllStaticPrices();
    renderProducts();
    renderCart();
    showToast(`Devise affichée : ${state.currency}`);
  });

  // Cart open/close
  document.getElementById("cartOpenBtn").addEventListener("click", openCartDrawer);
  document.getElementById("cartCloseBtn").addEventListener("click", closeCartDrawer);
  document.getElementById("cartBackdrop").addEventListener("click", closeCartDrawer);

  // Promo code
  document.getElementById("applyPromoBtn").addEventListener("click", () => {
    const code = document.getElementById("promoInput").value.trim().toUpperCase();
    const feedback = document.getElementById("promoFeedback");
    if (code === "BAMBA10") {
      state.promoApplied = true;
      feedback.textContent = "✓ Code BAMBA10 appliqué (-10%)";
      feedback.style.color = "#4ade80";
      renderCart();
    } else {
      state.promoApplied = false;
      feedback.textContent = "Code invalide. Essayez BAMBA10";
      feedback.style.color = "#f87171";
      renderCart();
    }
  });

  // Checkout demo toast
  document.getElementById("checkoutBtn").addEventListener("click", () => {
    if (state.cart.length === 0) {
      showToast("Ajoute au moins un article avant de commander !");
      return;
    }
    showToast("🏀 Maquette Design — Commande prête pour Wave / Orange Money !");
  });

  // Quick View close & add
  document.getElementById("qvCloseBtn").addEventListener("click", () => {
    document.getElementById("quickViewModal").hidden = true;
  });

  document.getElementById("quickViewModal").addEventListener("click", e => {
    if (e.target.id === "quickViewModal") {
      document.getElementById("quickViewModal").hidden = true;
    }
  });

  document.getElementById("qvAddBtn").addEventListener("click", () => {
    if (state.qvProductId) {
      addProductById(state.qvProductId, state.qvSize);
      document.getElementById("quickViewModal").hidden = true;
    }
  });

  // Mobile Menu
  const mobileNav = document.getElementById("mobileNav");
  document.getElementById("mobileMenuBtn").addEventListener("click", () => {
    mobileNav.classList.toggle("open");
  });
  document.querySelectorAll(".mobile-link").forEach(link => {
    link.addEventListener("click", () => mobileNav.classList.remove("open"));
  });

  // Newsletter
  document.getElementById("newsletterForm").addEventListener("submit", e => {
    e.preventDefault();
    const email = document.getElementById("newsletterEmail").value.trim();
    if (email) {
      showToast(`🔥 Bienvenue au Club Bamba Store (${email}) !`);
      e.target.reset();
    }
  });
});
