@extends('layout.layoutAdmin')

@section('title', 'E-codes')
@section('subtitle', 'The first list the system checks for every ingredient')
@section('action')
    <x-bi.search label="Search e-code or name" />
@endsection

@section('content')
    <x-bi.dataset title="E-codes" :rows="$ecodes" :action="route('admin.dataset-ecode.import')" columns="ecode, name, status">
        <tr><th>E-code</th><th>Name</th><th>Status</th></tr>
        @foreach ($ecodes as $row)
            <tr>
                <td>{{ $row->ecode }}</td>
                <td>{{ $row->name }}</td>
                <td><x-bi.badge :status="$row->status === 'haram' ? 'Non-halal' : $row->status" /></td>
            </tr>
        @endforeach
    </x-bi.dataset>
@endsection
