import React, { useState, useEffect } from 'react';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

function App() {
  const [photos, setPhotos] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [showUploadForm, setShowUploadForm] = useState(false);
  const [formData, setFormData] = useState({
    uploader_name: '',
    description: '',
    file: null
  });
  const [showQR, setShowQR] = useState(false);

  const currentUrl = window.location.href;
  const qrUrl = `https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=${encodeURIComponent(currentUrl)}`;

  useEffect(() => {
    fetchPhotos();
  }, []);

  const fetchPhotos = async () => {
    try {
      const response = await fetch(`${BACKEND_URL}/api/photos`);
      if (response.ok) {
        const data = await response.json();
        setPhotos(data);
      }
    } catch (error) {
      console.error('Error fetching photos:', error);
    }
  };

  const handleInputChange = (e) => {
    const { name, value, files } = e.target;
    if (name === 'file') {
      setFormData(prev => ({ ...prev, file: files[0] }));
    } else {
      setFormData(prev => ({ ...prev, [name]: value }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!formData.file || !formData.uploader_name || !formData.description) {
      alert('Por favor completa todos los campos');
      return;
    }

    setUploading(true);
    try {
      const submitData = new FormData();
      submitData.append('file', formData.file);
      submitData.append('uploader_name', formData.uploader_name);
      submitData.append('description', formData.description);

      const response = await fetch(`${BACKEND_URL}/api/photos/upload`, {
        method: 'POST',
        body: submitData
      });

      if (response.ok) {
        setFormData({ uploader_name: '', description: '', file: null });
        setShowUploadForm(false);
        fetchPhotos();
        alert('¡Foto subida exitosamente!');
      } else {
        const error = await response.json();
        alert(`Error: ${error.detail}`);
      }
    } catch (error) {
      console.error('Error uploading photo:', error);
      alert('Error al subir la foto');
    } finally {
      setUploading(false);
    }
  };

  const handleDownload = (filename, originalName) => {
    const downloadUrl = `${BACKEND_URL}/api/photos/download/${filename}`;
    const link = document.createElement('a');
    link.href = downloadUrl;
    link.download = originalName;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('es-ES', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-lg border-b-4 border-blue-500">
        <div className="container mx-auto px-4 py-6">
          <div className="flex flex-col md:flex-row items-center justify-between">
            <div className="text-center md:text-left mb-4 md:mb-0">
              <div className="flex items-center justify-center md:justify-start mb-2">
                <img 
                  src="/fnsi-logo.png" 
                  alt="FNSI Logo" 
                  className="h-12 md:h-16 w-auto mr-4"
                />
                <div>
                  <h1 className="text-xl md:text-2xl font-bold text-gray-800">Federación Nacional</h1>
                  <h2 className="text-lg md:text-xl text-gray-600">de Sindicatos Independientes</h2>
                </div>
              </div>
              <h3 className="text-xl md:text-2xl font-semibold text-blue-600 mb-1">Congreso 56</h3>
              <p className="text-gray-600">Comparte tus momentos especiales</p>
            </div>
            <div className="flex flex-col sm:flex-row gap-4">
              <button
                onClick={() => setShowQR(!showQR)}
                className="bg-green-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-green-700 transition-colors shadow-md"
              >
                {showQR ? 'Ocultar QR' : 'Mostrar QR'}
              </button>
              <button
                onClick={() => setShowUploadForm(!showUploadForm)}
                className="bg-blue-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors shadow-md"
              >
                {showUploadForm ? 'Cancelar' : 'Subir Foto'}
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* QR Code Section */}
      {showQR && (
        <div className="bg-white mx-4 mt-6 p-6 rounded-lg shadow-lg border-l-4 border-green-500">
          <div className="text-center">
            <h3 className="text-2xl font-bold text-gray-800 mb-4">Código QR para Compartir</h3>
            <p className="text-gray-600 mb-6">Escanea este código para acceder a la galería de fotos</p>
            <div className="flex justify-center">
              <div className="bg-white p-4 rounded-lg shadow-md border">
                <img 
                  src={qrUrl} 
                  alt="QR Code" 
                  className="border-4 border-gray-100 rounded-lg"
                />
              </div>
            </div>
            <p className="text-sm text-gray-500 mt-4 break-all max-w-lg mx-auto">{currentUrl}</p>
          </div>
        </div>
      )}

      {/* Upload Form */}
      {showUploadForm && (
        <div className="bg-white mx-4 mt-6 p-6 rounded-lg shadow-lg border-l-4 border-green-500">
          <h3 className="text-2xl font-bold text-gray-800 mb-6">Subir Nueva Foto</h3>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-gray-700 font-semibold mb-2">Tu Nombre:</label>
              <input
                type="text"
                name="uploader_name"
                value={formData.uploader_name}
                onChange={handleInputChange}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Ingresa tu nombre"
                required
              />
            </div>
            <div>
              <label className="block text-gray-700 font-semibold mb-2">Descripción:</label>
              <textarea
                name="description"
                value={formData.description}
                onChange={handleInputChange}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 h-24 resize-none"
                placeholder="Describe tu foto..."
                required
              />
            </div>
            <div>
              <label className="block text-gray-700 font-semibold mb-2">Seleccionar Foto:</label>
              <input
                type="file"
                name="file"
                onChange={handleInputChange}
                accept="image/*"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <button
              type="submit"
              disabled={uploading}
              className="w-full bg-blue-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {uploading ? 'Subiendo...' : 'Subir Foto'}
            </button>
          </form>
        </div>
      )}

      {/* Photos Gallery */}
      <div className="container mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <h3 className="text-3xl font-bold text-gray-800">Galería de Fotos</h3>
          <div className="text-gray-600">
            <span className="bg-green-100 text-green-800 px-3 py-1 rounded-full font-semibold">
              {photos.length} fotos compartidas
            </span>
          </div>
        </div>

        {photos.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-6xl text-gray-300 mb-4">📸</div>
            <h4 className="text-2xl font-semibold text-gray-600 mb-2">¡Sé el primero en compartir!</h4>
            <p className="text-gray-500">Aún no hay fotos. Comparte tus momentos especiales del Congreso 56.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {photos.map((photo) => (
              <div key={photo.id} className="bg-white rounded-lg shadow-lg overflow-hidden hover:shadow-xl transition-shadow">
                <div className="aspect-square overflow-hidden bg-gray-100">
                  <img
                    src={`${BACKEND_URL}/api/photos/view/${photo.filename}`}
                    alt={photo.description}
                    className="w-full h-full object-cover hover:scale-105 transition-transform duration-300"
                    loading="lazy"
                  />
                </div>
                <div className="p-4">
                  <div className="flex items-start justify-between mb-3">
                    <div className="flex-1">
                      <h4 className="font-semibold text-gray-800 mb-1">{photo.uploader_name}</h4>
                      <p className="text-gray-600 text-sm leading-relaxed">{photo.description}</p>
                    </div>
                  </div>
                  <div className="flex items-center justify-between text-xs text-gray-500 mb-3">
                    <span>{formatDate(photo.upload_date)}</span>
                    <span>{formatFileSize(photo.file_size)}</span>
                  </div>
                  <button
                    onClick={() => handleDownload(photo.filename, photo.original_name)}
                    className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg font-semibold hover:bg-blue-700 transition-colors"
                  >
                    Descargar Foto
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <footer className="bg-gray-800 text-white py-8 mt-12">
        <div className="container mx-auto px-4 text-center">
          <div className="mb-4">
            <div className="flex items-center justify-center mb-3">
              <div className="bg-red-600 text-white px-3 py-1 rounded mr-3">
                <span className="text-lg font-bold">FNSI</span>
              </div>
              <h3 className="text-xl font-bold">Federación Nacional de Sindicatos Independientes</h3>
            </div>
            <p className="text-gray-300">Congreso 56 - Compartiendo momentos especiales</p>
            <p className="text-gray-400 text-sm mt-2">El estudio, el mejoramiento y la defensa de los derechos de los trabajadores y sus familias</p>
          </div>
          <div className="text-gray-400 text-sm">
            <p>© 2024 FNSI. Todos los derechos reservados.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;