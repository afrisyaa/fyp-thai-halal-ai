@props(['ingredient'])
{{-- The (i) next to an ingredient, for the officer: how the status was decided, plus the AI review if there is one.
     "source" is set by the AI service (workflow/adapters.py and workflow/reasoning.py). --}}
@php
    $source = $ingredient['source'] ?? '';
    $found = '';
    foreach (['outside_list:' => 'Found outside the ingredient list. ', 'thai_text:' => 'Found in the original Thai text. ', 'product_name:' => 'Found in the product name. '] as $prefix => $text) {
        if (str_starts_with($source, $prefix)) {
            $found = $text;
            $source = substr($source, strlen($prefix));
        }
    }
    [$rule, $word] = array_pad(explode(':', $source, 2), 2, '');
    $how = [
        'reference' => 'This E-code is in our E-code table'.(empty($ingredient['ecode_name']) ? '' : ": {$ingredient['ecode_name']}").'.',
        'ecode_not_in_reference' => 'This E-code'.(empty($ingredient['ecode_name']) ? '' : " ({$ingredient['ecode_name']})").' is not in our E-code table yet, so an officer needs to check it.',
        'keyword' => "Matched \"{$word}\" in our list of haram and doubtful words.",
        'known_halal' => "Matched \"{$word}\" in our list of known halal ingredients.",
        'risk_term' => "Contains \"{$word}\". The label cannot prove how the animal was slaughtered.",
        'no_known_terms' => 'The SVM model does not know this word.',
        'svm_low_confidence' => 'The SVM model was not sure about this ingredient.',
        'svm_haram_unconfirmed' => 'The SVM model predicted non-halal, but the model alone cannot reject an ingredient.',
        'svm' => 'The SVM model predicted halal.',
        'llm_cleared' => 'The SVM model was not sure. The AI review found no risk, so the status was changed to Halal.',
        'llm_raised' => 'The SVM model predicted halal, but the AI review found a possible risk.',
        'no_ingredient_list' => 'No ingredient list was found on the label.',
    ][$rule] ?? '';

    // llm_reason is "what it is. Risk: ... Check: ..."
    $review = $ingredient['llm_reason'] ?? '';
    [$review, $check] = array_pad(explode(' Check: ', $review, 2), 2, '');
    [$about, $risk] = array_pad(explode(' Risk: ', $review, 2), 2, '');
    $id = 'info-'.\Illuminate\Support\Str::random(8);
@endphp
@if ($found.$how.$about)
    <span class="info {{ $check ? 'has-check' : '' }}">
        <button type="button" aria-label="{{ __('Details') }}: {{ $ingredient['ingredient'] ?? '' }}" aria-describedby="{{ $id }}"><x-bi.icon name="info" /></button>
        <span class="info-box" role="tooltip" id="{{ $id }}" lang="en">
            @if ($found.$how)<span><b>How it was checked</b>{{ $found.$how }}</span>@endif
            @if ($about)<span><b>AI review</b>{{ $about }}</span>@endif
            @if ($risk)<span><b>Risk</b>{{ ucfirst($risk) }}</span>@endif
            @if ($check)<span><b>What to check</b>{{ $check }}</span>@endif
        </span>
    </span>
@endif
