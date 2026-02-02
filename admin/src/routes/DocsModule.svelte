<script lang="ts">
    import axios, { type AxiosInstance } from 'axios';
    import { onMount } from 'svelte';
    import { Dialog, DialogContent, DialogHeader, DialogTitle } from '$lib/components/ui/dialog';
    import MonacoEditor from './Monaco.svelte';
    import { toast } from 'svelte-sonner';
    import { getBaseUrl } from '$lib/utils';

    const DocsModule = () => {}; // define DocsModule component

    let documents = [];
    let showPreview = false;
    let selectedResponse = '';
    let searchQuery = '';
    let dragActive = false;

    let uploadedContent = '';

    let file: File | null = null;
    let uploading = false;
    let fileInput: HTMLInputElement;
    let api: AxiosInstance | null = null;

    onMount(async () => {
        api = axios.create({ baseURL: getBaseUrl() });
        await fetchData();
    });

    async function fetchData() {
        if (!api) return;
        try {
            const docsResponse = await api.get('/kb');
            documents = docsResponse.data;
        } catch (error) {
            console.error('Error fetching data:', error);
        }
    }

    async function searchDocuments() {
        if (!api) return;
        try {
            if (!searchQuery.trim()) {
                await fetchData();
                return;
            }

            // Call the backend endpoint
            const response = await api.get('/kb/query', {
                params: {
                    q: searchQuery,
                    limit: 10, // Adjust this limit as needed
                    include_metadata: true,
                    strict: strictSearch,
                },
            });

            // Process the results from the backend
            documents = response.data;
        } catch (error) {
            console.error('Error searching documents:', error);
            documents = [];
            toast.error('Failed to search documents');
        }
    }

    async function handleDelete(docId: string) {
        if (!api) return;
        try {
            await api.delete(`/kb/${docId}`);
            await fetchData();
            toast.success('Document deleted successfully');
        } catch (error) {
            console.error('Error deleting document:', error);
            toast.error('Failed to delete document');
        }
    }

    function showResponsePopup(rawdata: string) {
        try {
            const parsedResponse = JSON.parse(rawdata);
            selectedResponse = JSON.stringify(parsedResponse, null, 2);
        } catch (error) {
            selectedResponse = rawdata;
        }
        showPreview = true;
    }

    function handleClickUpload() {
        fileInput?.click();
    }

    function handleFileChange(event: Event) {
        const target = event.target as HTMLInputElement;
        if (target.files) {
            file = target.files[0];
            previewFile();
        }
    }

    function previewFile() {
        if (!file) return;

        const reader = new FileReader();
        reader.onload = (e) => {
            if (e.target?.result) {
                uploadedContent = e.target.result as string; // Set uploadedContent here
            }
        };
        reader.readAsText(file);
    }

    async function handleFileUpload() {
        if (!file || !api) return;
        uploading = true;
        try {
            const reader = new FileReader();
            reader.onload = async (e) => {
                if (!e.target?.result || !api) return;
                const content = e.target.result as string;
                const response = await api.post('/kb', content, {
                    headers: { 'Content-Type': 'text/plain' },
                });
                await fetchData();
                uploadedContent = content;
                file = null;

                uploading = false;
            };
            reader.readAsText(file);
        } catch (error) {
            console.error('Error uploading document:', error);
            uploading = false;
        }
    }

    function handleDrop(e: DragEvent) {
        e.preventDefault();
        e.stopPropagation();
        dragActive = false;

        if (e.dataTransfer?.files && e.dataTransfer.files[0]) {
            file = e.dataTransfer.files[0];
            file.text().then((text) => {
                uploadedContent = text;
            });
        }
    }

    function showUploadedContent() {
        showPreview = true;
        selectedResponse = uploadedContent;
    }

    // search functions
    let strictSearch = false;

    function toggleStrictSearch() {
        strictSearch = !strictSearch;
    }

    // add reactivity for search query
    $: {
        if (searchQuery) {
            searchDocuments();
        } else {
            fetchData();
        }
    }
</script>

<div class="bg-white p-4 rounded-lg border">
    <div class="mb-6 max-w-xs rounded-lg border p-4">
        <h2 class="text-2xl font-bold text-blue-800 mb-4">Upload Document</h2>
        <div class="space-y-4">
            <!-- svelte-ignore a11y_click_events_have_key_events -->
            <!-- svelte-ignore a11y_no_static_element_interactions -->
            <div
                class={`border-2 border-dashed rounded-lg p-6 transition-colors cursor-pointer duration-300 ${dragActive ? 'border-blue-500 bg-blue-50' : 'border-gray-300'}`}
                on:drop={handleDrop}
                on:dragover={(e) => {
                    e.preventDefault();
                    dragActive = true;
                }}
                on:click={(e) => {
                    e.stopPropagation();
                    handleClickUpload();
                }}
            >
                <div class="text-center">
                    <div class="flex flex-col items-center justify-center">
                        <svg class="w-12 h-12 text-gray-400 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path
                                stroke-linecap="round"
                                stroke-linejoin="round"
                                stroke-width="2"
                                d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                            />
                        </svg>
                        <p class="mb-2 text-sm text-gray-500">
                            <span class="font-semibold">{file ? 'Selected' : 'Click/Drag to upload'}</span>
                        </p>
                        <p class="text-xs text-gray-500">{file ? file.name : 'Any text file'}</p>
                    </div>
                    <input bind:this={fileInput} type="file" class="hidden" on:change={handleFileChange} accept=".txt,.json,.md" />
                </div>
            </div>

            <div class="flex items-center gap-2 transition-all">
                <button
                    class="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg duration-500"
                    on:click={handleFileUpload}
                    disabled={!file || uploading}
                >
                    {uploading ? 'Uploading...' : 'Upload Document'}
                </button>

                <button
                    class=" hover:bg-green-700 text-white font-medium py-2 px-2 rounded-lg duration-500 transition-all overflow-hidden"
                    class:bg-green-600={uploadedContent}
                    on:click={showUploadedContent}
                >
                    👁️
                </button>
            </div>
        </div>
    </div>

    <div class="relative">
        <div class="flex items-center space-x-2">
            <h2 class="text-2xl font-bold text-blue-800">Document List ({documents.length})</h2>
            <button on:click={toggleStrictSearch} class=" flex hover:bg-gray-300 p-2 rounded-md bg-gray-200" class:bg-gray-400={strictSearch}>
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <!-- Background Circle -->
                    <circle cx="12" cy="12" r="10" fill="#d1d5db" />
                    <!-- T Letter -->
                    <text x="12" y="16" text-anchor="middle" fill="#ffffff" font-size="12" font-family="Arial" font-weight="bold">T</text>
                </svg> Exact
            </button>
            <input
                bind:value={searchQuery}
                class="flex-1 bg-white border border-gray-300 rounded-lg p-2 my-4 focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Search documents..."
            />
        </div>

        <div class="space-y-2">
            {#each documents as d}
                <div class="relative bg-white p-2 rounded-lg border pt-2">
                    <div class="absolute left-2 -top-2 flex overflow-hidden rounded-full text-xs border border-gray-200 bg-white shadow-sm">
                        <span class="bg-gray-100 text-gray-600 px-2 py-0.5 font-medium">src</span>
                        <span class="bg-white text-gray-600 px-2 py-0.5 font-medium border-l border-gray-200">
                            {d.metadata?.source || 'kb'}
                        </span>
                    </div>
                    <button
                        type="button"
                        class="absolute -right-2 -top-2 p-1.5 text-red-600 hover:bg-red-50 rounded-full bg-white shadow-sm border border-gray-100"
                        on:click={() => handleDelete(d.id)}
                    >
                        <svg xmlns="http://www.w3.org/2000/svg" class="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
                            <path
                                fill-rule="evenodd"
                                d="M9 2a1 1 0 00-.894.553L7.382 4H4a1 1 0 000 2v10a2 2 0 002 2h8a2 2 0 002-2V6a1 1 0 100-2h-3.382l-.724-1.447A1 1 0 0011 2H9zM7 8a1 1 0 012 0v6a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v6a1 1 0 102 0V8a1 1 0 00-1-1z"
                                clip-rule="evenodd"
                            />
                        </svg>
                    </button>

                    <button
                        type="button"
                        on:click={() => showResponsePopup(d.doc.split('-----')[1])}
                        on:keydown={(e) => e.key === 'Enter' && showResponsePopup(d.doc.split('-----')[1])}
                        class="cursor-pointer text-left hover:bg-slate-100 w-full rounded-md p-1"
                    >
                        <h3 class="font-semibold text-lg text-blue-700">
                            {d.id || 'Unknown Type'}
                        </h3>
                        <p class="text-gray-600 text-sm mt-0.5">
                            {d?.doc.split('-----')[0] || 'No description'}
                        </p>
                    </button>
                </div>
            {/each}
        </div>
    </div>
</div>

<Dialog bind:open={showPreview}>
    <DialogContent class="p-2 h-full min-w-[50vw]">
        <DialogHeader>
            <DialogTitle>Json Response Preview</DialogTitle>
        </DialogHeader>
        <MonacoEditor bind:code={selectedResponse} language="json" />
    </DialogContent>
</Dialog>
