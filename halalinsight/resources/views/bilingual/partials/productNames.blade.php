{{-- Halal officer pages: when the distributor typed the product name in Thai, show an English name above it.
     The Thai name stays visible, because that is the name on the label. --}}
<script>
    (async () => {
        const cells = [...document.querySelectorAll('.product-name')].filter((cell) => /[\u0E00-\u0E7F]/.test(cell.textContent));
        if (!cells.length) return;

        const query = new URLSearchParams();
        new Set(cells.map((cell) => cell.dataset.product)).forEach((id) => query.append('products[]', id));

        try {
            const response = await fetch(@json(route('bi.staff.product-names')) + '?' + query, { headers: { Accept: 'application/json' } });
            if (!response.ok) return; // keep the Thai name
            const names = (await response.json()).names || {};

            cells.forEach((cell) => {
                const english = names[cell.dataset.product];
                if (!english) return;
                const top = document.createElement('div');
                top.lang = 'en';
                top.textContent = english;
                const original = document.createElement('div');
                original.lang = 'th';
                original.style.cssText = 'color: #757575; font-size: 13px;';
                original.textContent = cell.textContent.trim();
                cell.replaceChildren(top, original);
            });
        } catch (error) {
            // keep the Thai name
        }
    })();
</script>
