function updateTimer() {
    const timerElement = document.querySelector('.timer');
    if (!timerElement) return;
    
    const hoursElement = document.querySelector('.time-block:nth-child(1) .time-number');
    const minutesElement = document.querySelector('.time-block:nth-child(3) .time-number');
    const secondsElement = document.querySelector('.time-block:nth-child(5) .time-number');
    
    if (!hoursElement || !minutesElement || !secondsElement) return;
    
    let hours = parseInt(hoursElement.textContent);
    let minutes = parseInt(minutesElement.textContent);
    let seconds = parseInt(secondsElement.textContent);
    
    // Уменьшаем время
    seconds--;
    
    if (seconds < 0) {
        seconds = 59;
        minutes--;
        
        if (minutes < 0) {
            minutes = 59;
            hours--;
            
            if (hours < 0) {
                // Таймер истек
                location.reload();
                return;
            }
        }
    }
    
    // Обновляем отображение
    hoursElement.textContent = hours.toString().padStart(2, '0');
    minutesElement.textContent = minutes.toString().padStart(2, '0');
    secondsElement.textContent = seconds.toString().padStart(2, '0');
    
    // Анимация при смене секунд
    secondsElement.style.transform = 'scale(1.1)';
    setTimeout(() => {
        secondsElement.style.transform = 'scale(1)';
    }, 200);
}

// Запускаем таймер каждую секунду
setInterval(updateTimer, 1000);

// Случайный счетчик покупателей
function updateBuyerCounter() {
    const counterElement = document.querySelector('.buyer-number');
    if (!counterElement) return;
    
    let currentCount = parseInt(counterElement.textContent);
    // Добавляем случайное число от 1 до 3
    currentCount += Math.floor(Math.random() * 3) + 1;
    
    counterElement.textContent = currentCount;
    counterElement.style.animation = 'none';
    setTimeout(() => {
        counterElement.style.animation = 'countUp 0.5s ease-out';
    }, 10);
}

setInterval(updateBuyerCounter, 30000 + Math.random() * 30000);