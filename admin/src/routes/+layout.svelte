<script>
    import '../app.css';
    import { onMount } from 'svelte';

    let DOCS_URL = '';
    // function to get base url then make base_url:8000/
    export const getBaseUrl = () => {
        const url = window.location.origin.split(':')[0] + ':' + window.location.origin.split(':')[1] + ':' + 8000;
        return url;
    };
    // alert()

    onMount(() => {
        DOCS_URL = getBaseUrl() + '/docs/';
    });
</script>


<div class="bg-blue-600 text-white text-center py-2">
    <h1 class="text-xl font-bold">ATDev AI Admin <a href={DOCS_URL} class="text-lg hover:text-blue-300 bg-black text-white rounded-md p-1">📄Docs</a></h1>
</div>
<slot />
