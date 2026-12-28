{{-- Ingredients + the original Thai label text, so both sides can check the same thing.
     The English name always stays visible, because that is what the halal check used. --}}
@php
    $showThai = app()->getLocale() === 'th' && auth()->user()?->status === 'distributor';
    $thai = $showThai ? app(\App\Services\ThaiTranslator::class)->cachedDetails($product) : null;
@endphp
<section class="card">
    <div class="card-head"><h2>{{ __('Ingredient Analysis') }}</h2></div>
    <div class="ingredients">
        @forelse ($product->ingredient_results ?? [] as $ingredient)
            @php($status = $ingredient['status'] ?? '')
            <div class="ingredient {{ ['doubtful' => 'orange', 'non-halal' => 'red'][strtolower($status)] ?? '' }}">
                @php($name = $ingredient['ingredient'] ?? '')
                @php($thaiName = $thai['ingredients'][trim(preg_replace('/\s+/u', ' ', $name))] ?? null)
                <div class="ingredient-name">@if ($thaiName)<span lang="th">{{ $thaiName }}</span><small lang="en">{{ $name }}</small>@else{{ $name }}@endif</div>
                <div class="ingredient-end">
                    <x-bi.badge :status="$status" />
                    @if (auth()->user()?->status === 'staff')<x-bi.ingredient-info :ingredient="$ingredient" />@endif
                </div>
            </div>
        @empty
            <p class="muted">-</p>
        @endforelse
    </div>

    @if ($product->raw_ocr_text)
        <details class="text">
            <summary>{{ __('Original Thai label text') }}</summary>
            <p lang="th">{{ $product->raw_ocr_text }}</p>
        </details>
    @endif
    @if ($product->translated_text)
        <details class="text">
            <summary>{{ __('Translated ingredient text (English)') }}</summary>
            <p lang="en">{{ $product->translated_text }}</p>
        </details>
    @endif
</section>

{{-- Thai is not ready yet: wait for it, then put the Thai names above the English ones --}}
@if ($showThai && ! $thai && ($product->ingredient_results || filled($product->note)))
    <script>
        window.addEventListener('DOMContentLoaded', async () => {
            try {
                const details = await fetchTranslation(@json(route('bi.distributor.analysis-history.details-th', $product)));

                const addThai = (element, thai) => {
                    const english = document.createElement('small');
                    english.lang = 'en';
                    english.textContent = element.textContent.trim();
                    const text = document.createElement('span');
                    text.lang = 'th';
                    text.textContent = thai;
                    element.replaceChildren(text, english);
                };

                document.querySelectorAll('.ingredient-name').forEach((cell) => {
                    const thai = (details.ingredients || {})[cell.textContent.trim().replace(/\s+/g, ' ')];
                    if (thai) addThai(cell, thai);
                });
                const note = document.getElementById('officer-note');
                if (note && details.note) addThai(note, details.note);
            } catch (error) {
                // keep the English text
            }
        });
    </script>
@endif
