@extends('bilingual.layout.layoutResult')

@php
    $market = $product->market_analysis ?? [];
    $scores = [
        ['demand_score', 'user', 'Demand'],
        ['trend_score', 'trend', 'Trend'],
        ['sentiment_score', 'spark', 'Sentiment'],
        ['average_rating', 'star', 'Rating'],
        ['competition_score', 'people', 'Competition'],
    ];

    // the saved recommendation is one text with 5 numbered parts, the page shows them separately
    $headings = [['ok', 'Halal status'], ['trend', 'Market opportunity'], ['brief', 'Business recommendation'], ['target', 'Market strategy']];
    $read = function (?string $text): array {
        preg_match_all('/^(\d)\. [^:\n]+: (.+)$/mu', str_replace("\r", '', (string) $text), $found);

        return array_combine($found[1], $found[2]);
    };
    $parts = $read($product->recommendation);
    $split = count($parts) === 5;
    $suitability = $split ? trim($parts[5]) : null;

    // Thai page: use the Thai text when it is ready, otherwise the script below waits for it
    $translate = app()->getLocale() === 'th' && filled($product->recommendation);
    $thai = $translate ? app(\App\Services\ThaiTranslator::class)->cachedRecommendation($product) : null;
    $thai = $thai && (! $split || count($read($thai)) === 5) ? $thai : null;
    $shown = $thai && $split ? $read($thai) : $parts;
@endphp

@section('content')
    <section class="banner">
        <span class="tile"><x-bi.icon name="ok" /></span>
        <div>
            <h2>{{ __('Halal Approved') }}</h2>
            <p>{{ __('All ingredients are verified for halal compliance.') }}</p>
        </div>
        <div class="score">
            <b>{{ isset($market['marketability_score']) ? number_format($market['marketability_score'], 1).'%' : '-' }}</b>
            <span>{{ __('Market Score') }}</span>
        </div>
    </section>

    <div class="result">
        <div class="stack">
            <section class="card">
                <div class="card-head"><h2>{{ __('Marketability Analysis') }}</h2></div>
                <div class="card-body">
                    @foreach ($scores as [$key, $icon, $label])
                        @continue(! isset($market[$key]))
                        <div class="score-row {{ $market[$key] < 50 ? 'low' : '' }}">
                            <span class="name"><x-bi.icon :name="$icon" />{{ __($label) }}</span>
                            <span class="bar"><i style="width: {{ max(0, min(100, $market[$key])) }}%"></i></span>
                            <b>{{ number_format($market[$key], 1) }}%</b>
                        </div>
                    @endforeach
                    <p class="small" style="margin-top: 10px">{{ __('Low competition score = crowded market.') }}</p>
                </div>
            </section>
            @include('bilingual.partials.ingredients')
            @include('bilingual.partials.labelImage')
        </div>

        <div class="stack">
            <section class="card">
                <div class="card-head"><h2>{{ __('Price Suggestion') }}</h2></div>
                <div class="card-body">
                    <dl class="pairs">
                        <div><dt>{{ __('Category') }}</dt><dd>{{ $product->category ? __($product->category) : '-' }}</dd></div>
                        <div>
                            <dt>{{ __('Suggested price') }}</dt>
                            <dd>{{ isset($market['suggested_price_min'], $market['suggested_price_max']) ? 'RM'.number_format($market['suggested_price_min'], 2).' - RM'.number_format($market['suggested_price_max'], 2) : '-' }}</dd>
                        </div>
                    </dl>
                    @if ($suitability)
                        <div class="fit {{ $suitability === 'Suitable' ? '' : 'orange' }}">
                            <x-bi.icon name="{{ $suitability === 'Suitable' ? 'ok' : 'warn' }}" />
                            <b>{{ __($suitability) }}</b>
                            <span class="muted">{{ __('for the Malaysian market') }}</span>
                        </div>
                    @endif
                </div>
            </section>

            <section class="card advice">
                <div class="card-head"><h2>{{ __('AI Recommendations') }}</h2><x-bi.icon name="spark" /></div>
                <div class="card-body" style="padding-top: 12px">
                    @if ($translate)
                        <p id="recommendation-note" class="small" role="status">{{ __($thai ? 'Translated by AI. The English version is the original.' : 'Translating to Thai...') }}</p>
                    @endif
                    <div id="recommendation" lang="{{ $thai ? 'th' : 'en' }}">
                        @if ($split)
                            @foreach ($headings as $i => [$icon, $heading])
                                <div class="item">
                                    <x-bi.icon :name="$icon" />
                                    <div><h3 lang="{{ app()->getLocale() }}">{{ __($heading) }}</h3><p data-part="{{ $i + 1 }}">{{ $shown[$i + 1] }}</p></div>
                                </div>
                            @endforeach
                        @else
                            <p data-part="all" style="white-space: pre-line">{{ $thai ?: $product->recommendation ?: '-' }}</p>
                        @endif
                    </div>
                    <p class="small" style="margin-top: 10px">{{ __('Decision support only. This is not an official halal certification.') }}</p>
                    @if ($translate)
                        <details id="recommendation-original" @if (! $thai) hidden @endif>
                            <summary>{{ __('Original recommendation (English)') }}</summary>
                            <p lang="en">{{ $product->recommendation }}</p>
                        </details>
                    @endif
                </div>
            </section>

            @include('bilingual.partials.reviewerNote')
        </div>
    </div>
@endsection

@section('script')
    @if ($translate && ! $thai)
        <script>
            // show the English text first, then swap in the Thai translation when it is ready
            (async () => {
                const note = document.getElementById('recommendation-note');
                try {
                    const { text } = await fetchTranslation(@json(route('bi.distributor.analysis-history.recommendation-th', $product)));
                    if (!text) throw new Error('not translated');
                    const thai = Object.fromEntries([...text.matchAll(/^(\d)\. [^:\n]+: (.+)$/gm)].map((part) => [part[1], part[2]]));
                    const boxes = [...document.querySelectorAll('[data-part]')];
                    if (boxes.some((box) => box.dataset.part !== 'all' && !thai[box.dataset.part])) throw new Error('missing part');
                    boxes.forEach((box) => { box.textContent = thai[box.dataset.part] || text; });
                    document.getElementById('recommendation').lang = 'th';
                    note.textContent = @json(__('Translated by AI. The English version is the original.'));
                    document.getElementById('recommendation-original').hidden = false;
                } catch (error) {
                    note.textContent = @json(__('AI recommendation is written in English.'));
                }
            })();
        </script>
    @endif
@endsection
