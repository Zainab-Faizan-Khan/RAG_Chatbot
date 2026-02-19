'use client';

import { useState } from 'react';
import { uploadDocument } from '@/lib/api';
import { UploadCloud, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';

export default function FileUploader() {
    const [status, setStatus] = useState<'idle' | 'uploading' | 'success' | 'error'>('idle');
    const [fileName, setFileName] = useState('');
    const [message, setMessage] = useState('');

    const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file) return;

        if (file.type !== 'application/pdf') {
            setStatus('error');
            setMessage('Please upload a PDF file.');
            return;
        }

        setFileName(file.name);
        setStatus('uploading');

        try {
            const result = await uploadDocument(file);
            setStatus('success');
            setMessage(`Processed ${result.chunks_processed} chunks successfully.`);
        } catch (error) {
            console.error(error);
            setStatus('error');
            setMessage('Upload failed. Check backend connection.');
        }
    };

    return (
        <div className="w-full max-w-sm mb-6">
            <label
                htmlFor="file-upload"
                className={`flex flex-col items-center justify-center w-full h-32 border-2 border-dashed rounded-xl cursor-pointer transition-all duration-200 group
          ${status === 'error' ? 'border-red-300 bg-red-50 hover:bg-red-100' :
                        status === 'success' ? 'border-emerald-300 bg-emerald-50 hover:bg-emerald-100' :
                            'border-gray-300 bg-gray-50 hover:border-indigo-400 hover:bg-indigo-50'}
        `}
            >
                <div className="flex flex-col items-center justify-center pt-5 pb-6 text-center">
                    {status === 'uploading' ? (
                        <Loader2 className="w-8 h-8 text-indigo-500 animate-spin mb-2" />
                    ) : status === 'success' ? (
                        <CheckCircle className="w-8 h-8 text-emerald-500 mb-2" />
                    ) : status === 'error' ? (
                        <AlertCircle className="w-8 h-8 text-red-500 mb-2" />
                    ) : (
                        <UploadCloud className="w-8 h-8 text-gray-400 mb-2 group-hover:text-indigo-500 transition-colors" />
                    )}

                    <p className="text-sm text-gray-500 dark:text-gray-400 font-medium">
                        {status === 'uploading' ? 'Uploading & Processing...' :
                            status === 'success' ? 'Ready to Chat!' :
                                status === 'error' ? 'Error' :
                                    <span className="font-semibold text-indigo-600">Click to upload PDF</span>}
                    </p>
                    {fileName && <p className="text-xs text-gray-400 mt-1 truncate max-w-[200px]">{fileName}</p>}
                </div>
                <input id="file-upload" type="file" className="hidden" onChange={handleFileChange} accept=".pdf" disabled={status === 'uploading'} />
            </label>
            {message && (
                <p className={`text-xs text-center mt-2 ${status === 'error' ? 'text-red-500' : status === 'success' ? 'text-emerald-600' : 'text-gray-500'}`}>
                    {message}
                </p>
            )}
        </div>
    );
}
