<script lang="ts">
    import { Card } from '$lib/components/ui/card';
    import { Badge } from '$lib/components/ui/badge';
    import { Tooltip, TooltipContent, TooltipTrigger } from '$lib/components/ui/tooltip';
    import MonacoEditor from './Monaco.svelte';
    import { Dialog, DialogContent, DialogHeader, DialogTitle } from '$lib/components/ui/dialog';
    import { Button } from '$lib/components/ui/button';
    import { createEventDispatcher, onMount } from 'svelte';
    import { Input } from '$lib/components/ui/input';
    import { Textarea } from '$lib/components/ui/textarea';
    import axios from 'axios';
    import { getBaseUrl } from '$lib/utils';
    import { toast } from 'svelte-sonner'; // Update this import

    let api = axios.create({ baseURL: getBaseUrl() });

    export let logs: any[] = [];
    const dispatch = createEventDispatcher();

    let selectedLogForRag: any = null;
    let ragId = ''; // Add this line
    let ragPrompt = '';
    let ragContent = '';
    //
    let previewTitle = '';
    let selectedResponse = '';
    let logToDelete: any = null;
    let showPreviewModal = false;
    let showAddToRagDialog = false;
    let showDeleteConfirmation = false;

    const showResponsePopup = (rawdata: string, title: string = 'Preview') => {
        selectedResponse = rawdata;
        previewTitle = title;
        showPreviewModal = true;
    };

    function prettifyJson(jsonString) {
        try {
            const parsedJson = JSON.parse(jsonString);
            return JSON.stringify(parsedJson, null, 2);
        } catch (error) {
            return jsonString;
        }
    }

    const addToRag = async () => {
        try {
            const payload = `${ragPrompt}\n-----${ragContent}`;

            await api.post('/kb', payload, {
                headers: {
                    'Content-Type': 'text/plain',
                },
                params: {
                    id: ragId || undefined, // Only include id if it's not empty
                    source: 'logs',
                },
            });
            showAddToRagDialog = false;
            selectedLogForRag = null;
            ragPrompt = '';
            ragContent = '';
            ragId = ''; // Reset the ID field
            toast.success('Added to RAG successfully', {
                description: 'The content has been added to the knowledge base',
                action: {
                    label: 'Dismiss',
                    onClick: () => {},
                },
            });
        } catch (error) {
            console.error('Error adding to RAG:', error);
            toast.error('Failed to add to RAG', {
                description: error.response?.data?.detail || error.message,
                action: {
                    label: 'Retry',
                    onClick: () => addToRag(),
                },
            });
        }
    };

    const confirmDeleteLog = (logId: number) => {
        logToDelete = logs.find((log) => log.id === logId);
        showDeleteConfirmation = true;
    };

    const formatRequest = (request: string): string => {
        try {
            const parsed = JSON.parse(request);
            return parsed.prompt || request;
        } catch {
            return request;
        }
    };

    const deleteLog = async (logId: number) => {
        showDeleteConfirmation = false;
        try {
            const response = await api.delete(`/logs/${logId}`);
            if (response.status === 200) {
                dispatch('delete', { id: logId });
                logs = logs.filter((log) => log.id !== logId);
            } else {
                console.error('Failed to delete log');
            }
        } catch (error) {
            console.error('Error deleting log:', error);
        }
    };

    onMount(async () => {
        try {
            const response = await api.get('/logs');
            if (response.status === 200) {
                logs = response.data;
            } else {
                console.error('Failed to fetch logs');
            }
        } catch (error) {
            console.error('Error fetching logs:', error);
        }
    });
</script>

<Card>
    <div class="overflow-x-auto">
        <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-blue-50">
                <tr>
                    <th class="px-2 py-3 text-left text-xs font-medium text-blue-500 uppercase">ID</th>
                    <th class="px-2 py-3 text-left text-xs font-medium text-blue-500 uppercase">Timestamp</th>
                    <th class="px-2 py-3 text-left text-xs font-medium text-blue-500 uppercase">Request</th>
                    <th class="px-2 py-3 text-left text-xs font-medium text-blue-500 uppercase">Type</th>
                    <th class="px-2 py-3 text-left text-xs font-medium text-blue-500 uppercase">Inspect</th>
                    <th class="px-2 py-3 text-left text-xs font-medium text-blue-500 uppercase">Actions</th>
                </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
                {#each logs as log}
                    <tr class="hover:bg-gray-50">
                        <td class="px-2 py-4 whitespace-nowrap text-sm text-gray-500 w-10">{log.id}</td>
                        <td class="px-2 py-4 whitespace-nowrap text-sm text-gray-500 w-40 text-xs">
                            {new Date(log.timestamp).toLocaleString()}
                        </td>
                        <td class="px-2 py-4 text-sm">
                            <Tooltip>
                                <TooltipTrigger>
                                    <div class="max-w-xs text-left truncate">
                                        {formatRequest(log.request)}
                                    </div>
                                </TooltipTrigger>
                                <TooltipContent>
                                    <div class="max-w-md whitespace-pre-wrap">
                                        {formatRequest(log.request)}
                                    </div>
                                </TooltipContent>
                            </Tooltip>
                        </td>
                        <td class="px-2 py-4 whitespace-nowrap text-sm w-16">
                            {#if log.type}
                                <Badge variant="outline">{log.type}</Badge>
                            {/if}
                            {#if log.is_rag}
                                <Badge variant="secondary" class="ml-2">RAG</Badge>
                            {/if}
                        </td>
                        <td class="px-2 py-4 whitespace-nowrap text-sm text-gray-500">
                            <div class="inline-flex rounded-md shadow-sm" role="group">
                                <Button variant="outline" size="sm" on:click={() => showResponsePopup(prettifyJson(log.response), 'Response Preview')} class="rounded-l-lg">
                                    Response
                                </Button>
                                <Button
                                    variant="outline"
                                    size="sm"
                                    on:click={() => showResponsePopup(JSON.stringify(log.meta, null, 2), 'Metadata Preview')}
                                    class="rounded-r-lg border-l-0"
                                >
                                    Meta
                                </Button>
                            </div>
                        </td>
                        <td class="whitespace-nowrap text-sm text-gray-500">
                            <div class="flex space-x-2">
                                <Button
                                    variant="secondary"
                                    disabled={log.type != 'flow'}
                                    size="sm"
                                    on:click={() => {
                                        selectedLogForRag = log;
                                        ragPrompt = formatRequest(log.request);
                                        ragContent = log.response;
                                        showAddToRagDialog = true;
                                        ragId = log.id;
                                        setTimeout(() => {
                                            document.getElementById('rag-id').blur();
                                        }, 10);
                                    }}
                                >
                                    Add to RAG
                                </Button>
                                <Button variant="destructive" size="sm" on:click={() => confirmDeleteLog(log.id)} class="p-1">
                                    <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="1.5" stroke="currentColor" class="w-4 h-4">
                                        <path
                                            stroke-linecap="round"
                                            stroke-linejoin="round"
                                            d="M14.74 9l-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 01-2.244 2.077H8.084a2.25 2.25 0 01-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 00-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 013.478-.397m-1.551.266c.285.055.569.11.854.165M6.87 5.105a48.11 48.11 0 00-3.478-.397m15.138 0a48.108 48.108 0 01-3.478-.397M6.87 5.105c.34-.058.68-.113 1.022-.165m0 0a48.11 48.11 0 013.478-.397m-1.55.266c.285.055.569.11.854.165"
                                        />
                                    </svg>
                                </Button>
                            </div>
                        </td>
                    </tr>
                {/each}
            </tbody>
        </table>
    </div>
</Card>

<Dialog bind:open={showDeleteConfirmation}>
    <DialogContent>
        <DialogHeader>
            <DialogTitle>Confirm Delete</DialogTitle>
        </DialogHeader>
        <div class="p-4">Are you sure you want to delete this log entry?</div>
        <div class="flex justify-end space-x-2 p-4">
            <Button
                variant="outline"
                on:click={() => {
                    showDeleteConfirmation = false;
                    logToDelete = null;
                }}>Cancel</Button
            >
            <Button variant="destructive" on:click={() => deleteLog(logToDelete.id)}>Delete</Button>
        </div>
    </DialogContent>
</Dialog>

<Dialog bind:open={showAddToRagDialog}>
    <DialogContent>
        <DialogHeader>
            <DialogTitle>Add to RAG</DialogTitle>
        </DialogHeader>
        <div class="py-2">
            <label for="rag-id" class="block text-sm font-medium text-gray-700">ID (optional)</label>
            <Input id="rag-id" bind:value={ragId} class="mt-1" placeholder="This id will be RAG doc's ID if provided, else sha256" />
        </div>
        <div class="py-2">
            <label for="rag-prompt" class="block text-sm font-medium text-gray-700">Prompt</label>
            <Input id="rag-prompt" bind:value={ragPrompt} class="mt-1" />
        </div>
        <div class="py-2">
            <label for="rag-content" class="block text-sm font-medium text-gray-700">Content</label>
            <Textarea id="rag-content" bind:value={ragContent} class="mt-1" />
        </div>
        <div class="flex justify-end space-x-2 pt-4">
            <Button
                variant="outline"
                on:click={() => {
                    showAddToRagDialog = false;
                    selectedLogForRag = null;
                    ragPrompt = '';
                    ragContent = '';
                    ragId = ''; // Clear ID field
                }}>Cancel</Button
            >
            <Button variant="default" on:click={addToRag}>Add</Button>
        </div>
    </DialogContent>
</Dialog>

<Dialog bind:open={showPreviewModal}>
    <DialogContent class="min-w-[90vw] h-full p-0">
        <DialogHeader>
            <DialogTitle>{previewTitle}</DialogTitle>
        </DialogHeader>
        <div class="mt-4 monaco-container">
            <MonacoEditor bind:code={selectedResponse} language="json" />
        </div>
    </DialogContent>
</Dialog>

<style>
    .truncate {
        max-width: 300px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
</style>
