@extends('layout.layoutAdmin')

@section('title', 'Halal Ingredients')
@section('subtitle', 'The records used to train the halal model')
@section('action')
    <x-bi.search label="Search ingredient" />
@endsection

@section('content')
    <x-bi.dataset title="Halal Ingredients" :rows="$halal" :action="route('admin.dataset-halal.import')" columns="id, name, label">
        <tr><th>ID</th><th>Name</th><th>Label</th></tr>
        @foreach ($halal as $row)
            <tr>
                <td style="padding: 1rem;">{{ $row->id }}</td>
                <td>{{ $row->name }}</td>
                <td><x-bi.badge :status="$row->label === 'haram' ? 'Non-halal' : $row->label" /></td>
            </tr>
        @endforeach
    </x-bi.dataset>
@endsection
