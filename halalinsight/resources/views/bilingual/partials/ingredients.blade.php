{{-- Ingredient table + the original Thai label text, so both sides can check the same thing.
     The English name always stays visible, because that is what the halal check used. --}}
@php
    $statusColour = fn ($status) => match ($status) {
        'Doubtful' => 'darkorange',
        'Non-Halal', 'Non-halal' => 'darkred',
        default => 'darkgreen',
    };
@endphp

<div class="card2">
    <h2 style="font-size: 20px;">{{ __('Ingredient Analysis') }}</h2>
    @if (app()->getLocale() === 'th')
        <p style="color: #666; font-size: 14px; margin-top: 0;">{{ __('Ingredient names come from the English translation.') }}</p>
    @endif
    <hr>

    <table>
        <tr>
            <th>{{ __('Ingredient') }}</th>
            <th>{{ __('Status') }}</th>
        </tr>
        @foreach ($product->ingredient_results ?? [] as $ingredient)
            <tr>
                <td class="ingredient-name">{{ $ingredient['ingredient'] ?? '' }}</td>
                <td style="color: {{ $statusColour($ingredient['status'] ?? '') }};">
                    {{ __($ingredient['status'] ?? '') }}
                </td>
            </tr>
        @endforeach
    </table>

    @if ($product->raw_ocr_text)
        <details style="margin-top: 1rem;">
            <summary style="cursor: pointer; font-weight: bold;">{{ __('Original Thai label text') }}</summary>
            <p lang="th" style="white-space: pre-line; color: #444; font-size: 15px; line-height: 1.6;">{{ $product->raw_ocr_text }}</p>
        </details>
    @endif
    @if ($product->translated_text)
        <details style="margin-top: 0.5rem;">
            <summary style="cursor: pointer; font-weight: bold;">{{ __('Translated ingredient text (English)') }}</summary>
            <p lang="en" style="white-space: pre-line; color: #444; font-size: 15px; line-height: 1.6;">{{ $product->translated_text }}</p>
        </details>
    @endif
    <br>
</div>

{{-- Thai page of the distributor: put the Thai names above the English ones, and translate the officer note --}}
@if (app()->getLocale() === 'th' && auth()->user()?->status === 'distributor')
    <script>
        window.addEventListener('DOMContentLoaded', async () => {
            try {
                const response = await fetch(@json(route('bi.distributor.analysis-history.details-th', $product)), { headers: { Accept: 'application/json' } });
                if (!response.ok) return; // keep the English text
                const details = await response.json();

                const addThai = (element, thai) => {
                    const english = document.createElement('div');
                    english.lang = 'en';
                    english.style.cssText = 'color: #757575; font-size: 13px;';
                    english.textContent = element.textContent.trim();
                    const text = document.createElement('div');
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
