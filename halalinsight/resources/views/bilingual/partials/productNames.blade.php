{{-- Halal officer pages: ask for the English name of products typed in Thai, when it is not in the cache yet --}}
<script>
    (async () => {
        const names = [...document.querySelectorAll('.product-name')];
        if (!names.length) return;

        const query = new URLSearchParams();
        new Set(names.map((name) => name.dataset.product)).forEach((id) => query.append('products[]', id));

        try {
            const english = (await fetchTranslation(@json(route('bi.staff.product-names')) + '?' + query)).names || {};

            names.forEach((name) => {
                if (!english[name.dataset.product]) return;
                const thai = name.textContent.trim();
                name.textContent = english[name.dataset.product];
                name.title = thai;
                if (name.dataset.both === '1') {
                    const original = document.createElement('small');
                    original.lang = 'th';
                    original.textContent = thai;
                    name.append(original);
                }
            });
        } catch (error) {
            // keep the Thai name
        }
    })();
</script>
