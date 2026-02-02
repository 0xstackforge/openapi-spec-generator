<script lang="ts">
    import { Toaster } from '$lib/components/ui/sonner';
    import Logs from './LogsModule.svelte';
    import Docs from './DocsModule.svelte';

    let activeTab: 'logs' | 'documents' = 'logs';

</script>

<div class="px-16 mx-auto py-4">
    <div class="border-b border-gray-200">
        <div class="flex space-x-4">
            <button
                class={`pb-2 px-1 ${activeTab === 'logs' ? 'border-b-2 border-blue-500 text-blue-600' : 'text-gray-500 hover:text-gray-700'}`}
                on:click={() => (activeTab = 'logs')}
            >
                Logs
            </button>
            <button
                class={`pb-2 px-1 ${activeTab === 'documents' ? 'border-b-2 border-blue-500 text-blue-600' : 'text-gray-500 hover:text-gray-700'}`}
                on:click={() => (activeTab = 'documents')}
            >
                Documents
            </button>
        </div>
    </div>

    <div class="mt-4">
        {#if activeTab === 'logs'}
            <Logs />
        {:else}
            <Docs />
            
        {/if}
    </div>
</div>



<!-- <Toaster /> -->
<Toaster richColors />
