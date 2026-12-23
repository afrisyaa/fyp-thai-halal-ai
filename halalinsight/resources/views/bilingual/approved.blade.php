@extends('bilingual.layout.layoutDistributor')

<title>{{ __('Analysis History') }}</title>

@section('style')
    <style>
        .nav.active {
            background-color: rgb(22, 163, 74);
            color: #fff;
        }
    </style>
@endsection

@section('content')
    <section>
        <a href="{{ route('bi.distributor.analysis-history') }}" class="nav-back">🡰 {{ __('Back to Analysis History') }}</a><br>
        <p style="margin-top: 2%; margin-bottom: 0; font-size: 30px; font-weight: bold;">{{ __('Verification Result') }}</p>
        <p style="font-size: 17px; color: #666; margin-top: 1%;">{{ __('AI analysis results for :name', ['name' => $product->product_name]) }}</p>

        <div class="card-container">
            <div class="card2" style="background-color: #00FF75; border: 1px solid #005b3b; padding-top: 0; padding-bottom: 0;">
                <dl class="product-details2">
                    <dt>
                        <h2>{{ __('Halal Approved') }}</h2>
                        <p style="color: #333; font-size: 17px;">{{ __('All ingredients are verified for halal compliance.') }}</p>
                    </dt>
                    <dd style="text-align: center;">
                        <h2>{{ number_format($product->market_analysis['marketability_score'] ?? 0, 1) }}%</h2>
                        <p style="color: #333; font-size: 17px;">{{ __('Market Analysis') }}</p>
                    </dd>
                </dl>
            </div>
        </div>

        <div class="card-container3">
            <div class="card-container4">
                <div class="card2">
                    <h2 style="font-size: 20px;">{{ __('Marketability Analysis') }}</h2>
                    <hr>
                    <div class="card-container">
                        <div class="card2" style="border: 1px solid #005b3b;">
                            <p style="color: #333; font-size: 15px; font-weight: bold;">{{ __('Demand Score') }}</p>
                            <p style="color: darkgreen; font-size: 14px; font-weight: bold;">{{ number_format($product->market_analysis['demand_score'] ?? 0, 1) }}%</p>
                        </div>
                        <div class="card2" style="border: 1px solid #0008ff;">
                            <p style="color: #333; font-size: 15px; font-weight: bold;">{{ __('Sentiment Score') }}</p>
                            <p style="color: darkblue; font-size: 14px; font-weight: bold;">{{ number_format($product->market_analysis['sentiment_score'] ?? 0, 1) }}%</p>
                        </div>
                    </div>
                    <div class="card-container">
                        <div class="card2" style="border: 1px solid #ff0000;">
                            <p style="color: #333; font-size: 15px; font-weight: bold;">{{ __('Competition Score') }}</p>
                            <p style="color: darkred; font-size: 14px; font-weight: bold;">{{ number_format($product->market_analysis['competition_score'] ?? 0, 1) }}%</p>
                        </div>
                        <div class="card2" style="border: 1px solid #ff8400;">
                            <p style="color: #333; font-size: 15px; font-weight: bold;">{{ __('Trend Score') }}</p>
                            <p style="color: darkorange; font-size: 14px; font-weight: bold;">{{ number_format($product->market_analysis['trend_score'] ?? 0, 1) }}%</p>
                        </div>
                    </div>
                </div>

                <div class="card2">
                    <h2 style="font-size: 21px;">{{ __('Ingredient Image') }}</h2>
                    <a href="{{ route('distributor.analysis-history.review.image', $product) }}" target="_blank" rel="noopener">
                        <img class="ingredient-image" src="{{ route('distributor.analysis-history.review.image', $product) }}" alt="{{ __('Ingredient Image') }}: {{ $product->product_name }}">
                    </a>
                </div>

                @include('bilingual.partials.ingredients')
            </div>

            <div class="card-container4">
                <div class="card" style="margin-top: 8%;">
                    <h2>{{ __('Price Suggestion') }}</h2>
                    <hr>
                    <dl class="product-details" style="text-align: left;">
                        <dt>{{ __('Category:') }}</dt>
                        <dd>{{ $product->category ? __($product->category) : '' }}</dd>

                        <dt>{{ __('Price Range:') }}</dt>
                        <dd>RM{{ $product->market_analysis['suggested_price_min'] ?? '' }} - RM{{ $product->market_analysis['suggested_price_max'] ?? '' }}</dd>
                    </dl>
                </div>

                <div class="card2" style="background-color: #F9F9F9; border: 1px solid #909090;">
                    <h2 style="text-align: center;">{{ __('Reviewer Note:') }}</h2>
                    <hr>
                    @if($product->note=="")
                        <p style="margin-bottom: 5%; text-align: center;">{{ __('No note available from reviewer.') }}</p>
                    @else
                        <p id="officer-note" lang="en" style="margin-bottom: 5%; text-align: left;">{{ $product->note }}</p>
                    @endif
                </div>

                <div class="card2" style="background-color: #B9B9B9; border: 1px solid #909090;">
                    <h2 style="text-align: center;">{{ __('AI Recommendations:') }}</h2>
                    @php($translate = app()->getLocale() === 'th' && filled($product->recommendation))
                    @if ($translate)
                        <p id="recommendation-note" role="status" style="text-align: center; color: #444; font-size: 14px; margin-top: 0;">{{ __('Translating to Thai...') }}</p>
                    @endif
                    <hr>
                    <p id="recommendation" lang="en" style="margin-bottom: 5%; text-align: left; white-space: pre-line; line-height: 1.7;">{{ $product->recommendation }}</p>
                    @if ($translate)
                        <details id="recommendation-original" hidden>
                            <summary style="cursor: pointer; font-weight: bold;">{{ __('Original recommendation (English)') }}</summary>
                            <p lang="en" style="text-align: left; white-space: pre-line; line-height: 1.6; font-size: 14px;">{{ $product->recommendation }}</p>
                        </details>
                        <script>
                            // show the English text first, then swap in the Thai translation when it is ready
                            (async () => {
                                const note = document.getElementById('recommendation-note');
                                try {
                                    const response = await fetch(@json(route('bi.distributor.analysis-history.recommendation-th', $product)), { headers: { Accept: 'application/json' } });
                                    if (!response.ok) throw new Error(response.status);
                                    const box = document.getElementById('recommendation');
                                    box.textContent = (await response.json()).text;
                                    box.lang = 'th';
                                    note.textContent = @json(__('Translated by AI. The English version is the original.'));
                                    document.getElementById('recommendation-original').hidden = false;
                                } catch (error) {
                                    note.textContent = @json(__('AI recommendation is written in English.'));
                                }
                            })();
                        </script>
                    @endif
                </div>
            </div>
        </div>
    </section>
@endsection
