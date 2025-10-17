// src/routes/productRoutes.js (phiên bản mới)
const express = require('express');
const router = express.Router();
// Đổi tên hàm import cho rõ ràng hơn
const { getAllProducts, getProductByCode, createProduct, updateProduct, deleteProduct } = require('../controllers/productController');
const { authenticateJWT, authorizeRoles } = require('../middleware/auth');

router.get('/products', getAllProducts);
// URL bây giờ sẽ nhận một string mã QR, ví dụ: /api/products/QR-MANGO-....
router.get('/products/:code', getProductByCode);

// Protected CRUD (stubs now)
router.post('/products', authenticateJWT, authorizeRoles('editor', 'admin'), createProduct);
router.put('/products/:id', authenticateJWT, authorizeRoles('editor', 'admin'), updateProduct);
router.delete('/products/:id', authenticateJWT, authorizeRoles('admin'), deleteProduct);

module.exports = router;


// // Định nghĩa các đường dẫn (URL) cho API sản phẩm
// const express = require('express');
// const router = express.Router();
// const productController = require('../controllers/productController');

// router.get('/products', productController.getAllProducts);
// router.get('/products/:id', productController.getProductById);

// module.exports = router;