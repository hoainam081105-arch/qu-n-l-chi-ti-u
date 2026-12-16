-- phpMyAdmin SQL Dump
-- version 4.9.0.1
-- https://www.phpmyadmin.net/
--
-- Máy chủ: sql304.infinityfree.com
-- Thời gian đã tạo: Th10 14, 2026 lúc 12:01 PM
-- Phiên bản máy phục vụ: 11.4.13-MariaDB
-- Phiên bản PHP: 7.2.22

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
SET AUTOCOMMIT = 0;
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Cơ sở dữ liệu: `if0_42706526_moneyflow`
--

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `budgets`
--

CREATE TABLE `budgets` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `category_id` int(11) NOT NULL,
  `month_year` varchar(7) NOT NULL,
  `amount` decimal(15,2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `budgets`
--

INSERT INTO `budgets` (`id`, `user_id`, `category_id`, `month_year`, `amount`) VALUES
(1, 3, 6, '2026-06', '300000.00'),
(2, 3, 11, '2026-06', '4000000.00');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `categories`
--

CREATE TABLE `categories` (
  `id` int(11) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  `category_name` varchar(50) NOT NULL,
  `category_type` enum('income','expense') NOT NULL,
  `icon` varchar(50) DEFAULT 'fa-circle-dollar-to-slot',
  `color` varchar(20) DEFAULT '#64748b'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `categories`
--

INSERT INTO `categories` (`id`, `user_id`, `category_name`, `category_type`, `icon`, `color`) VALUES
(1, NULL, 'Lương', 'income', 'fa-money-check-dollar', '#10b981'),
(2, NULL, 'Thưởng', 'income', 'fa-gift', '#06b6d4'),
(3, NULL, 'Kinh doanh', 'income', 'fa-store', '#f59e0b'),
(4, NULL, 'Đầu tư', 'income', 'fa-chart-line', '#8b5cf6'),
(5, NULL, 'Khác (+)', 'income', 'fa-hand-holding-dollar', '#64748b'),
(6, NULL, 'Ăn uống', 'expense', 'fa-utensils', '#ef4444'),
(7, NULL, 'Đi lại', 'expense', 'fa-motorcycle', '#3b82f6'),
(8, NULL, 'Mua sắm', 'expense', 'fa-bag-shopping', '#ec4899'),
(9, NULL, 'Giải trí', 'expense', 'fa-gamepad', '#a855f7'),
(10, NULL, 'Học tập', 'expense', 'fa-book', '#10b981'),
(11, NULL, 'Hóa đơn', 'expense', 'fa-file-invoice-dollar', '#f43f5e'),
(12, NULL, 'Khác (-)', 'expense', 'fa-circle-minus', '#64748b');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `goals`
--

CREATE TABLE `goals` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `goal_name` varchar(100) NOT NULL,
  `target_amount` decimal(15,2) NOT NULL,
  `saved_amount` decimal(15,2) DEFAULT 0.00,
  `deadline` date DEFAULT NULL,
  `status` enum('active','completed') DEFAULT 'active',
  `icon` varchar(50) DEFAULT 'fa-bullseye',
  `color` varchar(20) DEFAULT '#f59e0b',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `goals`
--

INSERT INTO `goals` (`id`, `user_id`, `goal_name`, `target_amount`, `saved_amount`, `deadline`, `status`, `icon`, `color`, `created_at`) VALUES
(2, 1, 'Mua máy', '15000000.00', '8500000.00', '2026-09-15', 'active', 'fa-bullseye', '#f59e0b', '2026-08-19 08:43:34'),
(3, 1, 'Mua laptop', '12000000.00', '0.00', '2026-12-31', 'active', 'fa-bullseye', '#f59e0b', '2026-08-19 08:56:17');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `transactions`
--

CREATE TABLE `transactions` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `trans_date` date NOT NULL,
  `amount` decimal(15,2) NOT NULL,
  `type` enum('income','expense','transfer') NOT NULL,
  `category_id` int(11) DEFAULT NULL,
  `wallet_id` int(11) NOT NULL,
  `to_wallet_id` int(11) DEFAULT NULL,
  `note` varchar(255) DEFAULT '',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `transactions`
--

INSERT INTO `transactions` (`id`, `user_id`, `trans_date`, `amount`, `type`, `category_id`, `wallet_id`, `to_wallet_id`, `note`, `created_at`) VALUES
(9, 1, '2026-06-18', '192000.00', 'income', 1, 6, NULL, '', '2026-06-18 16:11:45'),
(10, 3, '2026-06-18', '3000000.00', 'income', 1, 10, NULL, '', '2026-06-18 16:24:11'),
(11, 3, '2026-06-18', '5000000.00', 'income', 2, 9, NULL, '', '2026-06-18 16:24:26'),
(12, 3, '2026-06-18', '3500000.00', 'expense', 11, 10, NULL, '', '2026-06-18 16:24:44'),
(13, 3, '2026-06-19', '1000000.00', 'income', 2, 9, NULL, 'Tiền thưởng (Từ đối soát số dư)', '2026-06-19 16:07:26'),
(14, 3, '2026-06-19', '500000.00', 'expense', 8, 9, NULL, '', '2026-06-19 16:09:02'),
(15, 3, '2026-06-19', '4000000.00', 'income', 2, 9, NULL, 'Tiền thưởng (Từ đối soát số dư)', '2026-06-19 16:09:27'),
(16, 3, '2026-06-19', '3000000.00', 'income', 1, 9, NULL, '', '2026-06-19 16:12:26'),
(17, 3, '2026-06-19', '200000.00', 'expense', 8, 9, NULL, '', '2026-06-19 16:24:23'),
(18, 3, '2026-06-19', '200000.00', 'expense', 11, 9, NULL, '', '2026-06-19 16:24:49'),
(19, 3, '2026-06-19', '200000.00', 'expense', 11, 9, NULL, '', '2026-06-19 16:31:54'),
(20, 3, '2026-06-19', '200000.00', 'income', 1, 9, NULL, '', '2026-06-19 16:33:26'),
(22, 3, '2026-06-19', '200000.00', 'expense', 10, 9, NULL, '', '2026-06-19 16:33:51'),
(23, 1, '2026-06-20', '5000.00', 'expense', 6, 4, NULL, '', '2026-06-20 03:34:51'),
(24, 1, '2026-06-20', '5000.00', 'expense', 7, 4, NULL, '', '2026-06-20 03:35:11'),
(25, 1, '2026-06-20', '10000.00', 'income', 2, 4, NULL, 'Tiền thưởng (Từ đối soát số dư)', '2026-06-20 03:43:30'),
(26, 3, '2026-06-20', '300000.00', 'expense', 6, 9, NULL, '', '2026-06-20 03:44:59'),
(30, 1, '2026-06-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-28 08:58:48'),
(31, 3, '2026-06-28', '0.00', 'transfer', NULL, 9, NULL, '[SYSTEM_AUDIT]', '2026-06-28 08:59:07'),
(32, 3, '2026-06-28', '5000000.00', 'expense', 9, 9, NULL, '', '2026-06-28 08:59:21'),
(33, 3, '2026-06-28', '5000000.00', 'income', 2, 9, NULL, 'Tiền dư (Tự đối soát)', '2026-06-28 08:59:47'),
(34, 3, '2026-06-28', '0.00', 'transfer', NULL, 9, NULL, '[SYSTEM_AUDIT]', '2026-06-28 08:59:47'),
(35, 3, '2026-06-28', '2000000.00', 'expense', 10, 9, NULL, '', '2026-06-28 09:00:03'),
(36, 3, '2026-06-28', '2000000.00', 'income', 2, 9, NULL, 'Tiền dư (Tự đối soát)', '2026-06-28 09:00:07'),
(37, 3, '2026-06-28', '0.00', 'transfer', NULL, 9, NULL, '[SYSTEM_AUDIT]', '2026-06-28 09:00:07'),
(38, 3, '2026-06-28', '500000.00', 'expense', 10, 9, NULL, '', '2026-06-28 09:00:33'),
(39, 3, '2026-06-28', '500000.00', 'income', 2, 9, NULL, 'Tiền dư (Tự đối soát)', '2026-06-28 09:00:43'),
(40, 3, '2026-06-28', '0.00', 'transfer', NULL, 9, NULL, '[SYSTEM_AUDIT]', '2026-06-28 09:00:43'),
(41, 3, '2026-06-28', '700000.00', 'income', 2, 9, NULL, '', '2026-06-28 09:01:06'),
(42, 3, '2026-06-28', '700000.00', 'expense', 12, 9, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-06-28 09:01:10'),
(43, 3, '2026-06-28', '0.00', 'transfer', NULL, 9, NULL, '[SYSTEM_AUDIT]', '2026-06-28 09:01:10'),
(44, 1, '2026-06-28', '24917.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-06-28 09:03:48'),
(45, 1, '2026-06-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-28 09:03:48'),
(46, 1, '2026-06-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-28 09:04:16'),
(47, 1, '2026-06-28', '684000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-06-28 09:06:21'),
(48, 1, '2026-06-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-28 09:06:21'),
(49, 1, '2026-06-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-28 09:08:56'),
(50, 1, '2026-06-28', '65000.00', 'expense', 8, 4, NULL, '', '2026-06-28 12:37:04'),
(51, 1, '2026-06-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-28 12:43:04'),
(52, 1, '2026-06-28', '35000.00', 'income', 1, 4, NULL, '', '2026-06-29 14:34:43'),
(53, 1, '2026-06-29', '10000.00', 'income', 2, 4, NULL, '', '2026-06-29 14:34:50'),
(54, 1, '2026-06-29', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-29 14:35:04'),
(55, 1, '2026-06-29', '50000.00', 'expense', 9, 4, NULL, '', '2026-06-30 09:44:39'),
(56, 1, '2026-06-30', '50000.00', 'expense', 6, 4, NULL, '', '2026-06-30 09:44:50'),
(57, 1, '2026-06-30', '50000.00', 'expense', 7, 4, NULL, '', '2026-06-30 09:44:59'),
(58, 1, '2026-06-30', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-30 09:45:24'),
(59, 1, '2026-06-30', '27000.00', 'expense', 6, 4, NULL, '', '2026-06-30 16:16:53'),
(60, 1, '2026-06-30', '140000.00', 'expense', 11, 4, NULL, '', '2026-06-30 16:17:13'),
(61, 1, '2026-06-30', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-30 16:17:28'),
(62, 1, '2026-06-30', '39214.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-06-30 16:18:35'),
(63, 1, '2026-06-30', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-06-30 16:18:35'),
(64, 1, '2026-07-01', '303000.00', 'income', 1, 4, NULL, '', '2026-07-01 15:58:46'),
(65, 1, '2026-07-01', '1410000.00', 'income', 2, 4, NULL, '', '2026-07-01 15:58:57'),
(66, 1, '2026-07-01', '50000.00', 'expense', 7, 4, NULL, '', '2026-07-01 15:59:23'),
(67, 1, '2026-07-01', '50000.00', 'expense', 11, 4, NULL, '', '2026-07-01 15:59:33'),
(68, 1, '2026-07-01', '95000.00', 'expense', 6, 4, NULL, '', '2026-07-01 16:00:19'),
(69, 1, '2026-07-01', '41736.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-07-01 16:05:26'),
(70, 1, '2026-07-01', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-01 16:05:26'),
(71, 1, '2026-07-01', '100000.00', 'expense', 8, 4, NULL, '', '2026-07-01 16:24:54'),
(72, 1, '2026-07-01', '100000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-01 16:25:03'),
(73, 1, '2026-07-01', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-01 16:25:03'),
(74, 1, '2026-07-01', '252000.00', 'income', 1, 4, NULL, '', '2026-07-02 02:33:34'),
(75, 1, '2026-07-02', '46000.00', 'income', 2, 4, NULL, '', '2026-07-02 02:33:43'),
(76, 1, '2026-07-02', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-02 02:34:11'),
(77, 1, '2026-07-02', '100000.00', 'expense', 8, 4, NULL, '', '2026-07-13 08:48:03'),
(78, 1, '2026-07-13', '150000.00', 'expense', 9, 4, NULL, '', '2026-07-13 08:48:20'),
(80, 1, '2026-07-13', '554000.00', 'expense', 6, 4, NULL, '', '2026-07-13 08:49:14'),
(81, 1, '2026-07-13', '90000.00', 'expense', 6, 4, NULL, '', '2026-07-13 08:49:33'),
(82, 1, '2026-07-13', '300000.00', 'income', 2, 4, NULL, '', '2026-07-13 08:50:06'),
(83, 1, '2026-07-13', '500000.00', 'income', 1, 4, NULL, '', '2026-07-13 08:50:40'),
(84, 1, '2026-07-13', '99500.00', 'expense', 11, 4, NULL, '', '2026-07-13 08:51:02'),
(85, 1, '2026-07-13', '3133000.00', 'income', 1, 4, NULL, '', '2026-07-13 08:51:13'),
(86, 1, '2026-07-13', '107068.00', 'expense', 11, 4, NULL, '', '2026-07-13 08:51:40'),
(87, 1, '2026-07-13', '34838.00', 'expense', 11, 4, NULL, '', '2026-07-13 08:51:54'),
(88, 1, '2026-07-13', '300000.00', 'expense', 11, 4, NULL, '', '2026-07-13 08:52:10'),
(89, 1, '2026-07-13', '104000.00', 'income', 1, 4, NULL, '', '2026-07-13 08:52:21'),
(90, 1, '2026-07-13', '70000.00', 'expense', 8, 4, NULL, '', '2026-07-13 08:52:57'),
(91, 1, '2026-07-13', '50000.00', 'expense', 11, 4, NULL, '', '2026-07-13 08:53:05'),
(92, 1, '2026-07-13', '285000.00', 'expense', 11, 4, NULL, '', '2026-07-13 08:53:15'),
(93, 1, '2026-07-13', '10000.00', 'expense', 8, 4, NULL, '', '2026-07-13 08:54:10'),
(94, 1, '2026-07-13', '250000.00', 'expense', 10, 4, NULL, '', '2026-07-13 08:54:19'),
(95, 1, '2026-07-13', '5000000.00', 'expense', 9, 4, NULL, '', '2026-07-13 08:54:31'),
(96, 1, '2026-07-13', '396000.00', 'income', 5, 4, NULL, '', '2026-07-13 08:54:47'),
(97, 1, '2026-07-13', '792000.00', 'expense', 9, 4, NULL, '', '2026-07-13 08:55:03'),
(98, 1, '2026-07-13', '50000.00', 'expense', 11, 4, NULL, '', '2026-07-13 08:55:16'),
(99, 1, '2026-07-13', '104000.00', 'income', 5, 4, NULL, '', '2026-07-13 08:55:30'),
(100, 1, '2026-07-13', '278250.00', 'income', 5, 4, NULL, '', '2026-07-13 08:56:38'),
(101, 1, '2026-07-13', '1033000.00', 'expense', 11, 4, NULL, '', '2026-07-13 08:56:38'),
(102, 1, '2026-07-13', '613493.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-07-13 09:10:07'),
(103, 1, '2026-07-13', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-13 09:10:07'),
(105, 1, '2026-07-13', '289000.00', 'expense', 6, 4, NULL, '', '2026-07-15 16:11:05'),
(106, 1, '2026-07-15', '30677.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-15 16:15:17'),
(107, 1, '2026-07-15', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-15 16:15:17'),
(108, 1, '2026-07-15', '50000.00', 'expense', 7, 4, NULL, '', '2026-07-15 16:17:31'),
(109, 1, '2026-07-15', '50000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-15 16:17:32'),
(110, 1, '2026-07-15', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-15 16:17:32'),
(111, 1, '2026-07-17', '157000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-17 10:13:18'),
(112, 1, '2026-07-17', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-17 10:13:18'),
(113, 1, '2026-07-19', '942996.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-07-19 08:29:52'),
(114, 1, '2026-07-19', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-19 08:29:52'),
(115, 1, '2026-07-21', '1244359.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-21 16:00:46'),
(116, 1, '2026-07-21', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-21 16:00:46'),
(117, 1, '2026-07-23', '950000.00', 'expense', 10, 4, NULL, '', '2026-07-23 15:44:29'),
(118, 1, '2026-07-23', '150000.00', 'expense', 6, 4, NULL, '', '2026-07-23 15:44:56'),
(119, 1, '2026-07-23', '50000.00', 'expense', 7, 4, NULL, '', '2026-07-23 15:45:13'),
(120, 1, '2026-07-23', '834000.00', 'income', 1, 4, NULL, '', '2026-07-23 15:45:47'),
(121, 1, '2026-07-23', '50427.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-23 15:49:07'),
(122, 1, '2026-07-23', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-23 15:49:07'),
(123, 1, '2026-07-28', '604256.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-28 09:02:44'),
(124, 1, '2026-07-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-28 09:02:44'),
(125, 1, '2026-07-28', '16759.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-28 13:29:11'),
(126, 1, '2026-07-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-28 13:29:11'),
(127, 1, '2026-07-29', '137079.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-29 16:39:48'),
(128, 1, '2026-07-29', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-29 16:39:48'),
(129, 1, '2026-07-29', '5000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-07-29 16:50:51'),
(130, 1, '2026-07-29', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT]', '2026-07-29 16:50:51'),
(131, 1, '2026-07-30', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1883359,\"5\":205521,\"6\":348319,\"7\":313000,\"8\":20801}', '2026-07-29 17:40:26'),
(132, 1, '2026-07-31', '16000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-07-31 15:44:09'),
(133, 1, '2026-07-31', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1192359,\"5\":5521,\"6\":468319,\"7\":1100000,\"8\":20801}', '2026-07-31 15:44:09'),
(134, 1, '2026-08-04', '533878.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-04 14:36:40'),
(135, 1, '2026-08-04', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1616109,\"5\":5521,\"6\":254691,\"7\":356000,\"8\":20801}', '2026-08-04 14:36:40'),
(136, 1, '2026-08-05', '60000.00', 'income', 1, 6, NULL, '', '2026-08-05 16:24:33'),
(137, 1, '2026-08-05', '205000.00', 'expense', 6, 7, NULL, '', '2026-08-05 16:24:33'),
(138, 1, '2026-08-05', '80000.00', 'expense', 6, 4, NULL, '', '2026-08-05 16:24:49'),
(139, 1, '2026-08-05', '70000.00', 'expense', 7, 7, NULL, '', '2026-08-05 16:25:11'),
(140, 1, '2026-08-05', '31984.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-05 16:26:44'),
(141, 1, '2026-08-05', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":930109,\"5\":67521,\"6\":245707,\"7\":662000,\"8\":20801}', '2026-08-05 16:26:44'),
(142, 1, '2026-08-05', '100000.00', 'expense', 9, 4, NULL, '', '2026-08-05 16:32:31'),
(143, 1, '2026-08-05', '100000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-05 16:32:33'),
(144, 1, '2026-08-05', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":930109,\"5\":67521,\"6\":245707,\"7\":662000,\"8\":20801}', '2026-08-05 16:32:33'),
(145, 1, '2026-08-06', '346000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-06 15:42:02'),
(146, 1, '2026-08-06', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":880109,\"5\":67521,\"6\":471707,\"7\":832000,\"8\":20801}', '2026-08-06 15:42:02'),
(147, 1, '2026-08-06', '4046000.00', 'income', 1, 4, NULL, '', '2026-08-10 16:23:39'),
(148, 1, '2026-08-06', '219000.00', 'expense', 6, 4, NULL, '', '2026-08-10 16:23:39'),
(149, 1, '2026-08-10', '531628.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-10 16:24:47'),
(150, 1, '2026-08-10', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":5182507,\"5\":67521,\"6\":76681,\"7\":220000,\"8\":20801}', '2026-08-10 16:24:47'),
(151, 1, '2026-08-10', '540000.00', 'expense', 11, 4, NULL, '', '2026-08-10 16:25:49'),
(152, 1, '2026-08-10', '540000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-10 16:25:51'),
(153, 1, '2026-08-10', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":5182507,\"5\":67521,\"6\":76681,\"7\":220000,\"8\":20801}', '2026-08-10 16:25:51'),
(154, 1, '2026-08-11', '168000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-11 09:35:42'),
(155, 1, '2026-08-11', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":5182507,\"5\":67521,\"6\":244681,\"7\":220000,\"8\":20801}', '2026-08-11 09:35:42'),
(156, 1, '2026-08-11', '580000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-11 09:36:36'),
(157, 1, '2026-08-11', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":572507,\"5\":521,\"6\":311681,\"7\":1910000,\"8\":3520801}', '2026-08-11 09:36:36'),
(158, 1, '2026-08-11', '150000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-11 15:56:35'),
(159, 1, '2026-08-11', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":2072507,\"5\":521,\"6\":311681,\"7\":260000,\"8\":3520801}', '2026-08-11 15:56:35'),
(160, 1, '2026-08-11', '20000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-11 15:57:36'),
(161, 1, '2026-08-11', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":2072507,\"5\":521,\"6\":311681,\"7\":240000,\"8\":3520801}', '2026-08-11 15:57:36'),
(162, 1, '2026-08-12', '137000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-12 15:42:28'),
(163, 1, '2026-08-12', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1206507,\"5\":521,\"6\":495681,\"7\":285000,\"8\":4020801}', '2026-08-12 15:42:28'),
(164, 1, '2026-08-13', '250000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-13 15:51:29'),
(165, 1, '2026-08-13', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1356507,\"5\":521,\"6\":405681,\"7\":475000,\"8\":4020801}', '2026-08-13 15:51:29'),
(166, 1, '2026-08-14', '403677.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-14 15:51:03'),
(167, 1, '2026-08-14', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":915507,\"5\":403521,\"6\":153004,\"7\":362000,\"8\":4020801}', '2026-08-14 15:51:03'),
(168, 1, '2026-08-14', '200000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-14 15:51:55'),
(169, 1, '2026-08-14', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":915507,\"5\":403521,\"6\":153004,\"7\":362000,\"8\":4220801}', '2026-08-14 15:51:55'),
(170, 1, '2026-08-15', '545000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-15 08:06:01'),
(171, 1, '2026-08-15', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":954507,\"5\":3521,\"6\":451004,\"7\":970000,\"8\":4220801}', '2026-08-15 08:06:01'),
(172, 1, '2026-08-16', '101000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-16 09:30:41'),
(173, 1, '2026-08-16', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":830507,\"5\":3521,\"6\":451004,\"7\":1195000,\"8\":4220801}', '2026-08-16 09:30:41'),
(174, 1, '2026-08-18', '551000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-18 10:11:52'),
(175, 1, '2026-08-18', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":689507,\"5\":3521,\"6\":451004,\"7\":785000,\"8\":4220801}', '2026-08-18 10:11:52'),
(176, 1, '2026-08-18', '97000.00', 'expense', 11, 4, NULL, '', '2026-08-18 15:25:07'),
(177, 1, '2026-08-18', '97000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-18 15:25:11'),
(178, 1, '2026-08-18', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":689507,\"5\":3521,\"6\":451004,\"7\":785000,\"8\":4220801}', '2026-08-18 15:25:11'),
(179, 1, '2026-08-18', '37646.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-18 15:25:59'),
(180, 1, '2026-08-18', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":289507,\"5\":98525,\"6\":215354,\"7\":1288000,\"8\":4220801}', '2026-08-18 15:25:59'),
(181, 1, '2026-08-18', '2000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-18 15:41:20'),
(182, 1, '2026-08-18', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":289507,\"5\":98525,\"6\":215354,\"7\":1286000,\"8\":4220801}', '2026-08-18 15:41:20'),
(183, 1, '2026-08-19', '144000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-19 05:01:15'),
(184, 1, '2026-08-19', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":289507,\"5\":98525,\"6\":359354,\"7\":1286000,\"8\":4220801}', '2026-08-19 05:01:15'),
(185, 1, '2026-08-19', '4220000.00', 'expense', NULL, 8, NULL, 'Góp quỹ: Mua máy', '2026-08-19 08:43:49'),
(186, 1, '2026-08-19', '4220000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-19 08:44:15'),
(187, 1, '2026-08-19', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":289507,\"5\":98525,\"6\":359354,\"7\":1286000,\"8\":801}', '2026-08-19 08:44:15'),
(188, 1, '2026-08-19', '155000.00', 'expense', 6, 4, NULL, '', '2026-08-19 15:51:54'),
(189, 1, '2026-08-19', '7942.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-19 15:52:49'),
(190, 1, '2026-08-19', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":636507,\"5\":555525,\"6\":331296,\"7\":363000,\"8\":801}', '2026-08-19 15:52:49'),
(191, 1, '2026-08-20', '453900.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-20 09:54:18'),
(192, 1, '2026-08-20', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":636507,\"5\":555525,\"6\":587196,\"7\":561000,\"8\":801}', '2026-08-20 09:54:18'),
(193, 1, '2026-08-20', '65000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-21 01:54:53'),
(194, 1, '2026-08-20', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":636507,\"5\":555525,\"6\":587196,\"7\":496000,\"8\":801}', '2026-08-21 01:54:53'),
(195, 1, '2026-08-21', '139880.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-21 10:40:58'),
(196, 1, '2026-08-21', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":546627,\"5\":555525,\"6\":587196,\"7\":446000,\"8\":801}', '2026-08-21 10:40:58'),
(197, 1, '2026-08-23', '301000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-23 09:37:18'),
(198, 1, '2026-08-23', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":496627,\"5\":555525,\"6\":587196,\"7\":797000,\"8\":801}', '2026-08-23 09:37:18'),
(199, 1, '2026-08-23', '179000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-23 15:33:41'),
(200, 1, '2026-08-23', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":517627,\"5\":555525,\"6\":587196,\"7\":597000,\"8\":801}', '2026-08-23 15:33:41');
INSERT INTO `transactions` (`id`, `user_id`, `trans_date`, `amount`, `type`, `category_id`, `wallet_id`, `to_wallet_id`, `note`, `created_at`) VALUES
(201, 1, '2026-08-23', '250000.00', 'expense', NULL, 5, NULL, 'Góp quỹ: Mua máy', '2026-08-23 15:34:40'),
(202, 1, '2026-08-23', '250000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-23 15:36:39'),
(203, 1, '2026-08-23', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":517627,\"5\":305525,\"6\":587196,\"7\":597000,\"8\":801}', '2026-08-23 15:36:39'),
(204, 1, '2026-08-25', '42000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-25 14:58:55'),
(205, 1, '2026-08-25', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":517627,\"5\":305525,\"6\":587196,\"7\":555000,\"8\":801}', '2026-08-25 14:58:55'),
(206, 1, '2026-08-26', '302000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-26 15:32:43'),
(207, 1, '2026-08-26', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":439627,\"5\":189525,\"6\":587196,\"7\":447000,\"8\":801}', '2026-08-26 15:32:43'),
(208, 1, '2026-08-26', '156000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-08-26 15:33:29'),
(209, 1, '2026-08-26', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":595627,\"5\":189525,\"6\":587196,\"7\":447000,\"8\":801}', '2026-08-26 15:33:29'),
(210, 1, '2026-08-28', '32505.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-28 15:38:34'),
(211, 1, '2026-08-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":612627,\"5\":54525,\"6\":396691,\"7\":723000,\"8\":801}', '2026-08-28 15:38:34'),
(212, 1, '2026-08-30', '449945.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-08-30 16:11:23'),
(213, 1, '2026-08-30', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":474682,\"5\":54525,\"6\":104691,\"7\":703000,\"8\":801}', '2026-08-30 16:11:23'),
(214, 1, '2026-09-01', '255796.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-01 15:46:56'),
(215, 1, '2026-09-01', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":225682,\"5\":105525,\"6\":286487,\"7\":975000,\"8\":801}', '2026-09-01 15:46:56'),
(216, 1, '2026-09-02', '267000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-02 08:14:21'),
(217, 1, '2026-09-02', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":225682,\"5\":105525,\"6\":553487,\"7\":975000,\"8\":801}', '2026-09-02 08:14:21'),
(218, 1, '2026-09-02', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":225682,\"5\":105525,\"6\":553487,\"7\":975000,\"8\":801}', '2026-09-02 08:14:22'),
(219, 1, '2026-09-02', '80000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-02 08:29:51'),
(220, 1, '2026-09-02', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":225682,\"5\":105525,\"6\":553487,\"7\":1055000,\"8\":801}', '2026-09-02 08:29:51'),
(221, 1, '2026-09-03', '143000.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-09-03 10:13:06'),
(222, 1, '2026-09-03', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":225682,\"5\":105525,\"6\":553487,\"7\":912000,\"8\":801}', '2026-09-03 10:13:06'),
(223, 1, '2026-09-03', '94500.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-09-03 15:21:17'),
(224, 1, '2026-09-03', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":225682,\"5\":11025,\"6\":553487,\"7\":912000,\"8\":801}', '2026-09-03 15:21:17'),
(225, 1, '2026-09-03', '17845.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-03 15:22:24'),
(226, 1, '2026-09-03', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":85682,\"5\":8025,\"6\":436332,\"7\":1190000,\"8\":801}', '2026-09-03 15:22:24'),
(227, 1, '2026-09-03', '15845.00', 'expense', 11, 4, NULL, '', '2026-09-03 15:23:06'),
(228, 1, '2026-09-03', '15845.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-03 15:23:17'),
(229, 1, '2026-09-03', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":85682,\"5\":8025,\"6\":436332,\"7\":1190000,\"8\":801}', '2026-09-03 15:23:17'),
(230, 1, '2026-09-03', '530000.00', 'expense', NULL, 4, NULL, 'Góp quỹ: Mua máy', '2026-09-03 15:54:00'),
(231, 1, '2026-09-03', '530000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-03 15:54:39'),
(232, 1, '2026-09-03', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":555682,\"5\":8025,\"6\":436332,\"7\":190000,\"8\":801}', '2026-09-03 15:54:39'),
(233, 1, '2026-09-03', '168000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-04 03:29:32'),
(234, 1, '2026-09-03', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":555682,\"5\":8025,\"6\":604332,\"7\":190000,\"8\":801}', '2026-09-04 03:29:32'),
(235, 1, '2026-09-08', '320155.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-09-08 10:36:24'),
(236, 1, '2026-09-08', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":265682,\"5\":8025,\"6\":420177,\"7\":344000,\"8\":801}', '2026-09-08 10:36:24'),
(237, 1, '2026-09-08', '126874.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-09-08 16:04:26'),
(238, 1, '2026-09-08', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":169682,\"5\":34025,\"6\":16303,\"7\":691000,\"8\":801}', '2026-09-08 16:04:26'),
(239, 1, '2026-09-08', '147000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-08 16:05:41'),
(240, 1, '2026-09-08', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":169682,\"5\":34025,\"6\":163303,\"7\":691000,\"8\":801}', '2026-09-08 16:05:41'),
(241, 1, '2026-09-10', '4773362.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-10 07:51:46'),
(242, 1, '2026-09-10', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":4636044,\"5\":34025,\"6\":448303,\"7\":713000,\"8\":801}', '2026-09-10 07:51:46'),
(243, 1, '2026-09-13', '3500000.00', 'expense', NULL, 4, NULL, 'Góp quỹ: Mua máy', '2026-09-13 15:21:32'),
(244, 1, '2026-09-13', '3272690.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-13 15:25:10'),
(245, 1, '2026-09-13', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1375734,\"5\":25,\"6\":448303,\"7\":280000,\"8\":801}', '2026-09-13 15:25:10'),
(246, 1, '2026-09-16', '249886.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-09-16 15:18:19'),
(247, 1, '2026-09-16', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1365734,\"5\":138025,\"6\":61417,\"7\":289000,\"8\":801}', '2026-09-16 15:18:19'),
(248, 1, '2026-09-19', '433700.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-19 15:44:19'),
(249, 1, '2026-09-19', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1830434,\"5\":138025,\"6\":145417,\"7\":174000,\"8\":801}', '2026-09-19 15:44:19'),
(250, 1, '2026-09-26', '738867.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-09-26 16:08:48'),
(251, 1, '2026-09-26', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":752434,\"5\":31,\"6\":39544,\"7\":757000,\"8\":801}', '2026-09-26 16:08:48'),
(252, 1, '2026-09-26', '640000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-26 16:09:42'),
(253, 1, '2026-09-26', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1282434,\"5\":31,\"6\":39544,\"7\":867000,\"8\":801}', '2026-09-26 16:09:42'),
(254, 1, '2026-09-27', '1347041.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-09-28 06:25:24'),
(255, 1, '2026-09-27', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":1389475,\"5\":31,\"6\":409544,\"7\":1737000,\"8\":801}', '2026-09-28 06:25:24'),
(256, 1, '2026-09-28', '2267335.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-09-28 15:54:01'),
(257, 1, '2026-09-28', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":529475,\"5\":115031,\"6\":387209,\"7\":237000,\"8\":801}', '2026-09-28 15:54:01'),
(258, 1, '2026-10-02', '239000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-10-02 15:20:54'),
(259, 1, '2026-10-02', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":581475,\"5\":35031,\"6\":339209,\"7\":552000,\"8\":801}', '2026-10-02 15:20:54'),
(260, 1, '2026-10-04', '276000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-10-04 15:56:15'),
(261, 1, '2026-10-04', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":581475,\"5\":35031,\"6\":339209,\"7\":828000,\"8\":801}', '2026-10-04 15:56:15'),
(262, 1, '2026-10-05', '400960.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-10-05 15:19:34'),
(263, 1, '2026-10-05', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":507475,\"5\":107031,\"6\":475169,\"7\":1095000,\"8\":801}', '2026-10-05 15:19:34'),
(264, 1, '2026-10-09', '798735.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-10-09 11:27:34'),
(265, 1, '2026-10-09', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":521805,\"5\":36966,\"6\":475169,\"7\":352000,\"8\":801}', '2026-10-09 11:27:34'),
(266, 1, '2026-10-09', '4986000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-10-09 15:20:37'),
(267, 1, '2026-10-09', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":5507805,\"5\":36966,\"6\":475169,\"7\":352000,\"8\":801}', '2026-10-09 15:20:37'),
(268, 1, '2026-10-12', '609000.00', 'income', 2, 4, NULL, 'Tiền dư (Tự đối soát)', '2026-10-12 08:08:26'),
(269, 1, '2026-10-12', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":5457805,\"5\":36966,\"6\":475169,\"7\":1011000,\"8\":801}', '2026-10-12 08:08:26'),
(270, 1, '2026-10-14', '54400.00', 'expense', 12, 4, NULL, 'Chi tiêu quên ghi (Tự đối soát)', '2026-10-14 13:06:47'),
(271, 1, '2026-10-14', '0.00', 'transfer', NULL, 4, NULL, '[SYSTEM_AUDIT] {\"4\":4842805,\"5\":36966,\"6\":338769,\"7\":1708000,\"8\":801}', '2026-10-14 13:06:47');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `users`
--

CREATE TABLE `users` (
  `id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `fullname` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `users`
--

INSERT INTO `users` (`id`, `username`, `password`, `fullname`, `email`, `created_at`) VALUES
(1, 'admin', '$2y$10$ljJr5oBXHAuRfzNReB8OyeujYLa7eNW61IaKt0e4BBf5ab47MYYOm', 'Nam Nguyen', 'nhikkobiet12@gmail.com', '2026-06-13 17:57:59'),
(3, 'quanly', '$2y$10$ni7F4.ht1kChD9.ZQ3YtXOAu0uE10LYidFBa9u.e1wFUrH.lsuY7q', 'manh', 'nhikkobiet122@gmail.com', '2026-06-18 16:23:06'),
(4, 'Minhanh', '$2y$10$1GycFktMSlWmVKPol4RxausJonRQaVKUfnE6uS6tGcih8GW1ndT8.', 'Nguyễn Minh Anh', 'nm580481@gmail.com', '2026-08-20 17:03:40');

-- --------------------------------------------------------

--
-- Cấu trúc bảng cho bảng `wallets`
--

CREATE TABLE `wallets` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `wallet_name` varchar(50) NOT NULL,
  `balance` decimal(15,2) DEFAULT 0.00,
  `icon` varchar(50) DEFAULT 'fa-wallet',
  `color` varchar(20) DEFAULT '#3b82f6'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Đang đổ dữ liệu cho bảng `wallets`
--

INSERT INTO `wallets` (`id`, `user_id`, `wallet_name`, `balance`, `icon`, `color`) VALUES
(4, 1, 'techcombank', '4842805.00', 'fa-building-columns', '#ff2929'),
(5, 1, 'mbbank', '36966.00', 'fa-building-columns', '#2962ff'),
(6, 1, 'spefood', '338769.00', 'fa-wallet', '#ff5e29'),
(7, 1, 'ví', '1708000.00', 'fa-money-bill-wave', '#2c29ff'),
(8, 1, 'quỹ', '801.00', 'fa-wallet', '#ff29a6'),
(9, 3, '💵 Tiền mặt', '3900000.00', 'fa-money-bill-wave', '#10b981'),
(10, 3, '🏦 MB Bank', '4500000.00', 'fa-building-columns', '#2563eb'),
(11, 3, '🏦 Vietcombank', '3000000.00', 'fa-building-columns', '#059669'),
(12, 3, '📱 Momo', '0.00', 'fa-wallet', '#ec4899'),
(13, 3, 'techcombank', '4000000.00', 'fa-building-columns', '#ff2929'),
(14, 4, '💵 Tiền mặt', '0.00', 'fa-money-bill-wave', '#10b981'),
(15, 4, '🏦 MB Bank', '0.00', 'fa-building-columns', '#2563eb'),
(16, 4, '🏦 Vietcombank', '0.00', 'fa-building-columns', '#059669'),
(17, 4, '📱 Momo', '0.00', 'fa-wallet', '#ec4899');

--
-- Chỉ mục cho các bảng đã đổ
--

--
-- Chỉ mục cho bảng `budgets`
--
ALTER TABLE `budgets`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `unique_budget` (`user_id`,`category_id`,`month_year`),
  ADD KEY `category_id` (`category_id`);

--
-- Chỉ mục cho bảng `categories`
--
ALTER TABLE `categories`
  ADD PRIMARY KEY (`id`);

--
-- Chỉ mục cho bảng `goals`
--
ALTER TABLE `goals`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`);

--
-- Chỉ mục cho bảng `transactions`
--
ALTER TABLE `transactions`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`),
  ADD KEY `category_id` (`category_id`),
  ADD KEY `wallet_id` (`wallet_id`),
  ADD KEY `to_wallet_id` (`to_wallet_id`);

--
-- Chỉ mục cho bảng `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Chỉ mục cho bảng `wallets`
--
ALTER TABLE `wallets`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`);

--
-- AUTO_INCREMENT cho các bảng đã đổ
--

--
-- AUTO_INCREMENT cho bảng `budgets`
--
ALTER TABLE `budgets`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT cho bảng `categories`
--
ALTER TABLE `categories`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT cho bảng `goals`
--
ALTER TABLE `goals`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT cho bảng `transactions`
--
ALTER TABLE `transactions`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=272;

--
-- AUTO_INCREMENT cho bảng `users`
--
ALTER TABLE `users`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT cho bảng `wallets`
--
ALTER TABLE `wallets`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=18;

--
-- Các ràng buộc cho các bảng đã đổ
--

--
-- Các ràng buộc cho bảng `budgets`
--
ALTER TABLE `budgets`
  ADD CONSTRAINT `budgets_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `budgets_ibfk_2` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `goals`
--
ALTER TABLE `goals`
  ADD CONSTRAINT `goals_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;

--
-- Các ràng buộc cho bảng `transactions`
--
ALTER TABLE `transactions`
  ADD CONSTRAINT `transactions_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  ADD CONSTRAINT `transactions_ibfk_2` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`),
  ADD CONSTRAINT `transactions_ibfk_3` FOREIGN KEY (`wallet_id`) REFERENCES `wallets` (`id`),
  ADD CONSTRAINT `transactions_ibfk_4` FOREIGN KEY (`to_wallet_id`) REFERENCES `wallets` (`id`);

--
-- Các ràng buộc cho bảng `wallets`
--
ALTER TABLE `wallets`
  ADD CONSTRAINT `wallets_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
