let products = [];
const productGrid = document.getElementById('productGrid');
const searchInput = document.getElementById('searchInput');
const sectorBtns = document.querySelectorAll('.filter-btn');

async function loadProducts() {
    try {
        // Show skeletons
        renderSkeletons();
        
        const response = await fetch('products.json');
        products = await response.json();
        
        renderProducts(products);
    } catch (error) {
        console.error('Error loading products:', error);
        productGrid.innerHTML = '<p style="text-align:center; grid-column: 1/-1;">Error loading products. Please try again later.</p>';
    }
}

function renderSkeletons() {
    productGrid.innerHTML = '';
    for (let i = 0; i < 8; i++) {
        productGrid.innerHTML += `
            <div class="product-card">
                <div class="product-image skeleton"></div>
                <div class="product-info">
                    <div class="skeleton" style="height: 12px; width: 40%; margin-bottom: 8px;"></div>
                    <div class="skeleton" style="height: 20px; width: 80%; margin-bottom: 8px;"></div>
                    <div class="skeleton" style="height: 14px; width: 60%;"></div>
                </div>
            </div>
        `;
    }
}

function renderProducts(items) {
    productGrid.innerHTML = '';
    
    if (items.length === 0) {
        productGrid.innerHTML = '<p style="text-align:center; grid-column: 1/-1; color: var(--text-muted);">No products found matching your search.</p>';
        return;
    }

    items.forEach((p, index) => {
        const card = document.createElement('div');
        card.className = 'product-card animate-in';
        card.style.animationDelay = `${(index % 10) * 0.05}s`;
        
        card.innerHTML = `
            <img src="${p.image}" alt="${p.name}" class="product-image" onerror="this.src='https://placehold.co/400x533/1e293b/f8fafc?text=No+Image'">
            <div class="product-info">
                <span class="product-category">${p.category}</span>
                <h3 class="product-name">${p.name}</h3>
                <span class="product-sector"><i class="fas fa-building"></i> ${p.sector} • ${p.subSector}</span>
                <div class="product-footer">
                    <button class="btn-enquire" onclick="enquire('${p.name}')">Enquire</button>
                </div>
            </div>
        `;
        productGrid.appendChild(card);
    });
}

function enquire(productName) {
    const message = `Hi Sri Company, I am interested in ${productName}. Can you share the latest wholesale price?`;
    // Replace with actual Telegram Bot link or WhatsApp
    window.open(`https://t.me/HorecaDigitalCatalogBot?start=enquiry_${encodeURIComponent(productName)}`, '_blank');
}

// Search Logic
searchInput.addEventListener('input', (e) => {
    const term = e.target.value.toLowerCase();
    const activeSector = document.querySelector('.filter-btn.active').dataset.sector;
    filterItems(term, activeSector);
});

// Filter Logic
sectorBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        sectorBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        const term = searchInput.value.toLowerCase();
        const sector = btn.dataset.sector;
        filterItems(term, sector);
    });
});

function filterItems(term, sector) {
    const filtered = products.filter(p => {
        const matchesSearch = p.name.toLowerCase().includes(term) || p.category.toLowerCase().includes(term);
        const matchesSector = sector === 'all' || p.sector === sector || (sector === 'Mess' && p.sector === 'Canteen');
        return matchesSearch && matchesSector;
    });
    renderProducts(filtered);
}

// Init
loadProducts();
