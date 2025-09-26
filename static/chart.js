document.addEventListener("DOMContentLoaded", function() {
    // Graphique CA par mois
    const caMoisCanvas = document.getElementById('caMois');
    if (caMoisCanvas) {
        const labels = JSON.parse(caMoisCanvas.dataset.labels);
        const data = JSON.parse(caMoisCanvas.dataset.data);

        new Chart(caMoisCanvas.getContext('2d'), {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Chiffre d\'affaires par mois',
                    data: data,
                    backgroundColor: 'rgba(75, 192, 192, 0.5)',
                    borderColor: 'rgba(75, 192, 192, 1)',
                    borderWidth: 1
                }]
            },
            options: { scales: { y: { beginAtZero: true } } }
        });
    }

    // Graphique répartition CA par catégorie
    const caCatCanvas = document.getElementById('caCategorie');
    if (caCatCanvas) {
        const labels = JSON.parse(caCatCanvas.dataset.labels);
        const data = JSON.parse(caCatCanvas.dataset.data);

        new Chart(caCatCanvas.getContext('2d'), {
            type: 'pie',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Répartition CA par catégorie',
                    data: data,
                    backgroundColor: [
                        'rgba(255, 99, 132, 0.5)',
                        'rgba(54, 162, 235, 0.5)',
                        'rgba(255, 206, 86, 0.5)'
                    ],
                    borderColor: [
                        'rgba(255, 99, 132, 1)',
                        'rgba(54, 162, 235, 1)',
                        'rgba(255, 206, 86, 1)'
                    ],
                    borderWidth: 1
                }]
            },
            options: {}
        });
    }
});
